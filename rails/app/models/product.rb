# 商品マスタ。入力チェックはモデルに書く（チェック内容は画面の data-val-* 属性と合わせる）
class Product < ApplicationRecord
  UNIT_PRICE_RANGE = "単価は0～99999999の範囲で入力してください。"

  # 前後の空白を除き、空文字は NULL にする
  normalizes :product_code, :product_name, :category, with: ->(value) { value.strip.presence }

  validates :product_code, presence: { message: "商品コードを入力してください。" }
  validates :product_code, format: { with: Customer::CODE_FORMAT, message: "商品コードは半角英数字10文字以内で入力してください。" },
                           uniqueness: { message: ->(_object, data) { "商品コード「#{data[:value]}」は既に使用されています。" } },
                           allow_blank: true
  validates :product_name, presence: { message: "商品名を入力してください。" },
                           length: { maximum: 100, message: "商品名は100文字以内で入力してください。" }
  validates :category, length: { maximum: 50, message: "カテゴリは50文字以内で入力してください。" }
  validates :unit_price, presence: { message: "単価を入力してください。" }
  validates :unit_price, numericality: { only_integer: true, message: INVALID_FORMAT }, allow_blank: true
  validates :unit_price, numericality: { in: 0..99_999_999, message: UNIT_PRICE_RANGE }, allow_blank: true

  # 削除されていない商品
  scope :active, -> { where(is_deleted: false) }

  # 論理削除。lock_version が一致しなければ ActiveRecord::StaleObjectError
  def soft_delete!(lock_version)
    self.lock_version = lock_version
    update!(is_deleted: true)
  end
end
