from django.contrib import messages
from django.core.exceptions import BadRequest
from django.core.paginator import Paginator
from django.db.models import Q
from django.forms.models import model_to_dict
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import services
from .forms import (
    CustomerForm, CustomerSearchForm, OrderDetailFormSet, OrderForm, OrderSearchForm, ProductForm, ProductSearchForm,
)
from .models import Customer, Order, OrderStatus, Product
from .services import BusinessError

PAGE_SIZE = 10


def _paginate(queryset, page):
    return Paginator(queryset, PAGE_SIZE).get_page(max(1, page or 1))


def _posted_version(request):
    """一覧・詳細画面のボタンから送られる排他制御用のバージョン番号"""
    try:
        return int(request.POST['version'])
    except (KeyError, ValueError):
        raise BadRequest('version is required')


# ---------------------------------------------------------------- トップ

def home(request):
    return render(request, 'home/index.html', {
        'summary': services.dashboard_summary(),
        'recent_orders': Order.objects.select_related('customer').order_by('-order_id')[:5],
        'status_received': OrderStatus.RECEIVED.value,
    })


# ---------------------------------------------------------------- 顧客マスタ

def customer_index(request):
    cond = CustomerSearchForm(request.GET).conditions()
    customers = Customer.objects.filter(is_deleted=False).order_by('customer_code')
    # 入力された条件だけを絞り込みに追加する（大文字小文字は区別しない）
    if cond['customer_code']:
        customers = customers.filter(customer_code__istartswith=cond['customer_code'])
    if cond['customer_name']:
        customers = customers.filter(
            Q(customer_name__icontains=cond['customer_name']) | Q(customer_kana__icontains=cond['customer_name']))
    return render(request, 'customers/index.html', {'cond': cond, 'page_obj': _paginate(customers, cond['page'])})


def customer_create(request):
    form = CustomerForm(request.POST) if request.method == 'POST' else CustomerForm()
    if request.method == 'POST' and form.is_valid():
        try:
            customer = services.create_customer(form.cleaned_data)
        except BusinessError as e:
            form.add_error(None, str(e))
        else:
            messages.success(request, f'顧客「{customer.customer_name}」を登録しました。')
            return redirect('customer_index')
    return render(request, 'customers/edit.html', {'form': form, 'is_new': True})


def customer_edit(request, customer_id):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            try:
                services.update_customer(customer_id, form.cleaned_data)
            except BusinessError as e:
                form.add_error(None, str(e))
            else:
                messages.success(request, f'顧客「{form.cleaned_data["customer_name"]}」を更新しました。')
                return redirect('customer_index')
    else:
        customer = get_object_or_404(Customer, pk=customer_id, is_deleted=False)
        form = CustomerForm(initial=model_to_dict(customer))
    return render(request, 'customers/edit.html', {'form': form, 'is_new': False, 'customer_id': customer_id})


@require_POST
def customer_delete(request, customer_id):
    try:
        services.delete_customer(customer_id, _posted_version(request))
        messages.success(request, '顧客を削除しました。')
    except BusinessError as e:
        messages.error(request, str(e))
    return redirect('customer_index')


# ---------------------------------------------------------------- 商品マスタ

def product_index(request):
    cond = ProductSearchForm(request.GET).conditions()
    products = Product.objects.filter(is_deleted=False).order_by('product_code')
    if cond['product_code']:
        products = products.filter(product_code__istartswith=cond['product_code'])
    if cond['product_name']:
        products = products.filter(product_name__icontains=cond['product_name'])
    if cond['category']:
        products = products.filter(category=cond['category'])
    categories = (Product.objects.filter(is_deleted=False, category__isnull=False)
                  .values_list('category', flat=True).distinct().order_by('category'))
    return render(request, 'products/index.html', {
        'cond': cond, 'categories': categories, 'page_obj': _paginate(products, cond['page']),
    })


def product_create(request):
    form = ProductForm(request.POST) if request.method == 'POST' else ProductForm(initial={'unit_price': 0})
    if request.method == 'POST' and form.is_valid():
        try:
            product = services.create_product(form.cleaned_data)
        except BusinessError as e:
            form.add_error(None, str(e))
        else:
            messages.success(request, f'商品「{product.product_name}」を登録しました。')
            return redirect('product_index')
    return render(request, 'products/edit.html', {'form': form, 'is_new': True})


def product_edit(request, product_id):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            try:
                services.update_product(product_id, form.cleaned_data)
            except BusinessError as e:
                form.add_error(None, str(e))
            else:
                messages.success(request, f'商品「{form.cleaned_data["product_name"]}」を更新しました。')
                return redirect('product_index')
    else:
        product = get_object_or_404(Product, pk=product_id, is_deleted=False)
        form = ProductForm(initial=model_to_dict(product))
    return render(request, 'products/edit.html', {'form': form, 'is_new': False, 'product_id': product_id})


@require_POST
def product_delete(request, product_id):
    try:
        services.delete_product(product_id, _posted_version(request))
        messages.success(request, '商品を削除しました。')
    except BusinessError as e:
        messages.error(request, str(e))
    return redirect('product_index')


# ---------------------------------------------------------------- 受注

def order_index(request):
    cond = OrderSearchForm(request.GET).conditions()
    orders = Order.objects.select_related('customer').order_by('-order_date', '-order_id')
    if cond['order_no']:
        orders = orders.filter(order_no__icontains=cond['order_no'])
    if cond['customer_id'] is not None:
        orders = orders.filter(customer_id=cond['customer_id'])
    if cond['order_date_from']:
        orders = orders.filter(order_date__gte=cond['order_date_from'])
    if cond['order_date_to']:
        orders = orders.filter(order_date__lte=cond['order_date_to'])
    if cond['status'] is not None:
        orders = orders.filter(status=cond['status'])
    return render(request, 'orders/index.html', {
        'cond': cond,
        'customers': Customer.objects.filter(is_deleted=False).order_by('customer_code'),
        'statuses': OrderStatus.choices,
        'page_obj': _paginate(orders, cond['page']),
    })


def order_details(request, order_id):
    order = get_object_or_404(Order.objects.select_related('customer'), pk=order_id)
    return render(request, 'orders/details.html', {
        'order': order,
        'details': order.details.select_related('product'),
    })


def order_create(request):
    return _order_edit(request, None)


def order_edit(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    if request.method != 'POST' and not order.can_edit:
        messages.error(request, f'{order.status_name}の受注は変更できません。')
        return redirect('order_details', order_id=order_id)
    return _order_edit(request, order)


def _order_edit(request, order):
    """受注の登録（order が None）と変更で共通の処理"""
    if request.method == 'POST':
        form = OrderForm(request.POST)
        formset = OrderDetailFormSet(request.POST, prefix='details')
        # 入力エラーをまとめて表示するため、ヘッダと明細の両方を検証する
        header_is_valid, details_are_valid = form.is_valid(), formset.is_valid()
        if header_is_valid and details_are_valid:
            rows = [detail_form.cleaned_data for detail_form in formset]
            try:
                if order is None:
                    order = services.create_order(form.cleaned_data, rows)
                    messages.success(request, '受注を登録しました。')
                else:
                    services.update_order(order.order_id, form.cleaned_data, rows)
                    messages.success(request, '受注を更新しました。')
                return redirect('order_details', order_id=order.order_id)
            except BusinessError as e:
                form.add_error(None, str(e))
        error_messages = _order_error_messages(form, formset)
        if not formset.forms:
            formset = _detail_formset([])
    else:
        error_messages = []
        if order is None:
            form = OrderForm(initial={'order_date': timezone.localdate()})
            formset = _detail_formset([])
        else:
            form = OrderForm(initial={
                'version': order.version, 'order_date': order.order_date,
                'customer_id': order.customer_id, 'remarks': order.remarks,
            })
            formset = _detail_formset(order.details.values('product_id', 'unit_price', 'quantity'))

    return render(request, 'orders/edit.html', {
        'form': form,
        'formset': formset,
        'order': order,
        'error_messages': error_messages,
        'customers': Customer.objects.filter(is_deleted=False).order_by('customer_code'),
        'products': Product.objects.filter(is_deleted=False).order_by('product_code'),
    })


def _detail_formset(rows):
    """明細行の入力欄。行が無い場合は空行を 1 行表示する"""
    rows = list(rows) or [{'product_id': None, 'unit_price': 0, 'quantity': 1}]
    return OrderDetailFormSet(initial=rows, prefix='details')


def _order_error_messages(form, formset):
    """入力エラーを画面の項目順（明細は行番号順）に並べ、最後に業務エラーを付ける"""
    result = []
    for name in ('order_date', 'customer_id', 'remarks'):
        result.extend(form.errors.get(name, []))
    for detail_form in formset:
        for name in ('product_id', 'unit_price', 'quantity'):
            result.extend(detail_form.errors.get(name, []))
    result.extend(formset.non_form_errors())
    result.extend(form.non_field_errors())
    return result


@require_POST
def order_ship(request, order_id):
    return _change_status(request, order_id, services.ship_order, '出荷済にしました。')


@require_POST
def order_cancel(request, order_id):
    return _change_status(request, order_id, services.cancel_order, '受注をキャンセルしました。')


def _change_status(request, order_id, change, message):
    try:
        change(order_id, _posted_version(request))
        messages.success(request, message)
    except BusinessError as e:
        messages.error(request, str(e))
    return redirect('order_details', order_id=order_id)
