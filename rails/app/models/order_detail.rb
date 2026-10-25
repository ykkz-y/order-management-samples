# 受注明細
class OrderDetail < ApplicationRecord
  UNIT_PRICE_RANGE = "単価は0～99999999の範囲で入力してください。"
  QUANTITY_RANGE = "数量は1～9999の範囲で入力してください。"

  belongs_to :order
  belongs_to :product, optional: true # 商品が選択された行だけを明細にする（Order#replace_details の呼び出し元）

  validates :unit_price, presence: { message: UNIT_PRICE_RANGE }
  validates :unit_price, numericality: { only_integer: true, message: INVALID_FORMAT }, allow_blank: true
  validates :unit_price, numericality: { in: 0..99_999_999, message: UNIT_PRICE_RANGE }, allow_blank: true
  validates :quantity, presence: { message: QUANTITY_RANGE }
  validates :quantity, numericality: { only_integer: true, message: INVALID_FORMAT }, allow_blank: true
  validates :quantity, numericality: { in: 1..9999, message: QUANTITY_RANGE }, allow_blank: true
end
