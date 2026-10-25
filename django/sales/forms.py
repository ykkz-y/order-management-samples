from django import forms
from django.core.validators import RegexValidator

INVALID_FORMAT = '入力値の形式が正しくありません。'


# ---------------------------------------------------------------- 検索条件

class PagingForm(forms.Form):
    """検索条件の共通部分。不正な値が指定された項目は無視して検索する"""

    page = forms.IntegerField(required=False)

    def conditions(self):
        """入力された検索条件を dict で返す（未入力の項目は None）"""
        self.is_valid()
        values = {name: None for name in self.fields}
        for name, value in self.cleaned_data.items():
            values[name] = None if value == '' else value
        return values


class CustomerSearchForm(PagingForm):
    customer_code = forms.CharField(required=False)
    customer_name = forms.CharField(required=False)


class ProductSearchForm(PagingForm):
    product_code = forms.CharField(required=False)
    product_name = forms.CharField(required=False)
    category = forms.CharField(required=False)


class OrderSearchForm(PagingForm):
    order_no = forms.CharField(required=False)
    customer_id = forms.IntegerField(required=False)
    order_date_from = forms.DateField(required=False)
    order_date_to = forms.DateField(required=False)
    status = forms.IntegerField(required=False)


# ---------------------------------------------------------------- マスタ登録・編集

class CustomerForm(forms.Form):
    """顧客の登録・編集内容。未入力の任意項目は None（DB では NULL）として扱う"""

    version = forms.IntegerField(required=False)
    customer_code = forms.CharField(
        error_messages={'required': '顧客コードを入力してください。'},
        validators=[RegexValidator(r'^[0-9A-Za-z]{1,10}\Z', '顧客コードは半角英数字10文字以内で入力してください。')],
    )
    customer_name = forms.CharField(
        max_length=100,
        error_messages={'required': '顧客名を入力してください。', 'max_length': '顧客名は100文字以内で入力してください。'},
    )
    customer_kana = forms.CharField(
        required=False, empty_value=None, max_length=100,
        error_messages={'max_length': '顧客名カナは100文字以内で入力してください。'},
    )
    postal_code = forms.CharField(
        required=False, empty_value=None,
        validators=[RegexValidator(r'^\d{3}-\d{4}\Z', '郵便番号は 123-4567 の形式で入力してください。')],
    )
    address = forms.CharField(
        required=False, empty_value=None, max_length=200,
        error_messages={'max_length': '住所は200文字以内で入力してください。'},
    )
    tel = forms.CharField(
        required=False, empty_value=None,
        validators=[RegexValidator(r'^[0-9\-]{1,20}\Z', '電話番号は半角数字とハイフンで入力してください。')],
    )
    email = forms.CharField(
        required=False, empty_value=None, max_length=100,
        error_messages={'max_length': 'メールアドレスは100文字以内で入力してください。'},
        validators=[RegexValidator(r'^[^@]+@[^@]+\Z', 'メールアドレスの形式が正しくありません。')],
    )


class ProductForm(forms.Form):
    version = forms.IntegerField(required=False)
    product_code = forms.CharField(
        error_messages={'required': '商品コードを入力してください。'},
        validators=[RegexValidator(r'^[0-9A-Za-z]{1,10}\Z', '商品コードは半角英数字10文字以内で入力してください。')],
    )
    product_name = forms.CharField(
        max_length=100,
        error_messages={'required': '商品名を入力してください。', 'max_length': '商品名は100文字以内で入力してください。'},
    )
    category = forms.CharField(
        required=False, empty_value=None, max_length=50,
        error_messages={'max_length': 'カテゴリは50文字以内で入力してください。'},
    )
    unit_price = forms.DecimalField(
        min_value=0, max_value=99999999,
        error_messages={
            'required': '単価を入力してください。',
            'invalid': INVALID_FORMAT,
            'min_value': '単価は0～99999999の範囲で入力してください。',
            'max_value': '単価は0～99999999の範囲で入力してください。',
        },
    )


# ---------------------------------------------------------------- 受注登録・変更

class OrderForm(forms.Form):
    """受注ヘッダの入力内容"""

    version = forms.IntegerField(required=False)
    order_date = forms.DateField(error_messages={'required': '受注日を入力してください。', 'invalid': INVALID_FORMAT})
    customer_id = forms.IntegerField(error_messages={'required': '顧客を選択してください。', 'invalid': INVALID_FORMAT})
    remarks = forms.CharField(
        required=False, empty_value=None, max_length=500,
        error_messages={'max_length': '備考は500文字以内で入力してください。'},
    )


class OrderDetailForm(forms.Form):
    """受注明細 1 行分の入力内容。商品が未選択の行は登録時に無視する"""

    UNIT_PRICE_RANGE = '単価は0～99999999の範囲で入力してください。'
    QUANTITY_RANGE = '数量は1～9999の範囲で入力してください。'

    product_id = forms.IntegerField(required=False, error_messages={'invalid': INVALID_FORMAT})
    unit_price = forms.DecimalField(
        initial=0, min_value=0, max_value=99999999,
        error_messages={
            'required': UNIT_PRICE_RANGE, 'invalid': INVALID_FORMAT,
            'min_value': UNIT_PRICE_RANGE, 'max_value': UNIT_PRICE_RANGE,
        },
    )
    quantity = forms.IntegerField(
        initial=1, min_value=1, max_value=9999,
        error_messages={
            'required': QUANTITY_RANGE, 'invalid': INVALID_FORMAT,
            'min_value': QUANTITY_RANGE, 'max_value': QUANTITY_RANGE,
        },
    )


# 明細行は画面の JavaScript（order-edit.js）で追加・削除し、details-0-xxx の連番で送信される
OrderDetailFormSet = forms.formset_factory(OrderDetailForm, extra=0)
