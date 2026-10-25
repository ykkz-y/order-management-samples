import datetime
from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def comma(value):
    """金額・件数を 3 桁区切りで表示する（128000 -> 128,000）"""
    if value is None or value == '':
        return ''
    return f'{int(value):,}'


@register.filter
def input_value(value):
    """
    入力欄の value 属性に出す文字列にする。
    フォームの値は、初期表示では date / Decimal / int、再表示では入力された文字列になる。
    """
    if value is None:
        return ''
    if isinstance(value, datetime.date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return f'{value:f}'
    return str(value)
