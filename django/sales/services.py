"""業務ロジック。トランザクション・排他制御・金額計算はここで行う。"""

from decimal import ROUND_FLOOR, Decimal

from django.db import connection, transaction
from django.db.models import F, Sum
from django.utils import timezone

from .models import Customer, Order, OrderDetail, OrderStatus, Product

# 消費税率
TAX_RATE = Decimal('0.10')


class BusinessError(Exception):
    """画面にメッセージを表示して利用者に再操作を促す業務エラー"""


class ConcurrencyError(BusinessError):
    """楽観的排他制御エラー（他の利用者が先に更新・削除した）"""

    def __init__(self):
        super().__init__('他の利用者によってデータが更新または削除されています。最新の内容を確認してからやり直してください。')


def _update_with_version(queryset, version, **values):
    """
    version が一致する行だけを更新し、version を 1 進める（楽観的排他制御）。
    更新件数が 0 なら他の利用者が先に更新しているので ConcurrencyError にする。
    """
    updated = queryset.filter(version=version).update(
        version=F('version') + 1, updated_at=timezone.now(), **values)
    if updated == 0:
        raise ConcurrencyError()


# ---------------------------------------------------------------- 顧客

def _ensure_customer_code_is_unique(customer_code, exclude_id=None):
    duplicated = Customer.objects.filter(customer_code__iexact=customer_code).exclude(pk=exclude_id)
    if duplicated.exists():
        raise BusinessError(f'顧客コード「{customer_code}」は既に使用されています。')


def _customer_values(data):
    names = ('customer_code', 'customer_name', 'customer_kana', 'postal_code', 'address', 'tel', 'email')
    return {name: data[name] for name in names}


@transaction.atomic
def create_customer(data):
    _ensure_customer_code_is_unique(data['customer_code'])
    return Customer.objects.create(**_customer_values(data))


@transaction.atomic
def update_customer(customer_id, data):
    _ensure_customer_code_is_unique(data['customer_code'], exclude_id=customer_id)
    _update_with_version(
        Customer.objects.filter(pk=customer_id, is_deleted=False), data['version'], **_customer_values(data))


def delete_customer(customer_id, version):
    """論理削除"""
    _update_with_version(Customer.objects.filter(pk=customer_id, is_deleted=False), version, is_deleted=True)


# ---------------------------------------------------------------- 商品

def _ensure_product_code_is_unique(product_code, exclude_id=None):
    duplicated = Product.objects.filter(product_code__iexact=product_code).exclude(pk=exclude_id)
    if duplicated.exists():
        raise BusinessError(f'商品コード「{product_code}」は既に使用されています。')


def _product_values(data):
    names = ('product_code', 'product_name', 'category', 'unit_price')
    return {name: data[name] for name in names}


@transaction.atomic
def create_product(data):
    _ensure_product_code_is_unique(data['product_code'])
    return Product.objects.create(**_product_values(data))


@transaction.atomic
def update_product(product_id, data):
    _ensure_product_code_is_unique(data['product_code'], exclude_id=product_id)
    _update_with_version(
        Product.objects.filter(pk=product_id, is_deleted=False), data['version'], **_product_values(data))


def delete_product(product_id, version):
    _update_with_version(Product.objects.filter(pk=product_id, is_deleted=False), version, is_deleted=True)


# ---------------------------------------------------------------- 受注

def _next_order_no(order_date):
    """受注番号をシーケンスから採番する（ORD-yyyyMMdd-00001）"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT nextval('seq_order_no')")
        sequence = cursor.fetchone()[0]
    return f'ORD-{order_date:%Y%m%d}-{sequence % 100000:05d}'


def _build_details(rows):
    """入力された明細行（商品が選択された行のみ）から明細を組み立て、金額を計算する"""
    details = []
    for row in rows:
        if not row.get('product_id'):
            continue
        details.append(OrderDetail(
            row_no=len(details) + 1,
            product_id=row['product_id'],
            unit_price=row['unit_price'],
            quantity=row['quantity'],
            amount=row['unit_price'] * row['quantity'],
        ))
    if not details:
        raise BusinessError('明細を1行以上入力してください。')
    return details


def _amounts(details):
    sub_total = sum(detail.amount for detail in details)
    tax_amount = (sub_total * TAX_RATE).quantize(Decimal('1'), rounding=ROUND_FLOOR)
    return {'sub_total': sub_total, 'tax_amount': tax_amount, 'total_amount': sub_total + tax_amount}


def _insert_details(order_id, details):
    for detail in details:
        detail.order_id = order_id
    OrderDetail.objects.bulk_create(details)


@transaction.atomic
def create_order(header, rows):
    """
    受注を登録する。ヘッダと明細を 1 トランザクションで登録し、
    途中で例外が発生した場合はすべてロールバックされる。
    """
    details = _build_details(rows)
    order = Order.objects.create(
        order_no=_next_order_no(header['order_date']),
        order_date=header['order_date'],
        customer_id=header['customer_id'],
        status=OrderStatus.RECEIVED,
        remarks=header['remarks'],
        **_amounts(details),
    )
    _insert_details(order.order_id, details)
    return order


@transaction.atomic
def update_order(order_id, header, rows):
    """受注を変更する（明細は全件入れ替え）。変更できるのは「受注」状態のものだけ"""
    details = _build_details(rows)
    _update_with_version(
        Order.objects.filter(pk=order_id, status=OrderStatus.RECEIVED),
        header['version'],
        order_date=header['order_date'],
        customer_id=header['customer_id'],
        remarks=header['remarks'],
        **_amounts(details),
    )
    OrderDetail.objects.filter(order_id=order_id).delete()
    _insert_details(order_id, details)


def ship_order(order_id, version):
    _change_status(order_id, version, OrderStatus.SHIPPED)


def cancel_order(order_id, version):
    _change_status(order_id, version, OrderStatus.CANCELLED)


def _change_status(order_id, version, status):
    _update_with_version(Order.objects.filter(pk=order_id, status=OrderStatus.RECEIVED), version, status=status)


def dashboard_summary():
    """トップ画面の集計（キャンセル分は当月実績から除外）"""
    month_start = timezone.localdate().replace(day=1)
    next_month_start = (month_start.replace(year=month_start.year + 1, month=1) if month_start.month == 12
                        else month_start.replace(month=month_start.month + 1))
    monthly = (Order.objects
               .filter(order_date__gte=month_start, order_date__lt=next_month_start)
               .exclude(status=OrderStatus.CANCELLED))
    return {
        'monthly_order_count': monthly.count(),
        'monthly_total_amount': monthly.aggregate(total=Sum('total_amount'))['total'] or 0,
        'unshipped_count': Order.objects.filter(status=OrderStatus.RECEIVED).count(),
        'customer_count': Customer.objects.filter(is_deleted=False).count(),
        'product_count': Product.objects.filter(is_deleted=False).count(),
    }
