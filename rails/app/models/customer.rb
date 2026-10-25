# 顧客マスタ。入力チェックはモデルに書く（チェック内容は画面の data-val-* 属性と合わせる）
class Customer < ApplicationRecord
  CODE_FORMAT = /\A[0-9A-Za-z]{1,10}\z/

  # 前後の空白を除き、空文字は NULL にする
  normalizes :customer_code, :customer_name, :customer_kana, :postal_code, :address, :tel, :email,
             with: ->(value) { value.strip.presence }

  validates :customer_code, presence: { message: "顧客コードを入力してください。" }
  validates :customer_code, format: { with: CODE_FORMAT, message: "顧客コードは半角英数字10文字以内で入力してください。" },
                            uniqueness: { message: ->(_object, data) { "顧客コード「#{data[:value]}」は既に使用されています。" } },
                            allow_blank: true
  validates :customer_name, presence: { message: "顧客名を入力してください。" },
                            length: { maximum: 100, message: "顧客名は100文字以内で入力してください。" }
  validates :customer_kana, length: { maximum: 100, message: "顧客名カナは100文字以内で入力してください。" }
  validates :postal_code, format: { with: /\A\d{3}-\d{4}\z/, message: "郵便番号は 123-4567 の形式で入力してください。" },
                          allow_blank: true
  validates :address, length: { maximum: 200, message: "住所は200文字以内で入力してください。" }
  validates :tel, format: { with: /\A[0-9\-]{1,20}\z/, message: "電話番号は半角数字とハイフンで入力してください。" },
                  allow_blank: true
  validates :email, format: { with: /\A[^@]+@[^@]+\z/, message: "メールアドレスの形式が正しくありません。" },
                    length: { maximum: 100, message: "メールアドレスは100文字以内で入力してください。" },
                    allow_blank: true

  # 削除されていない顧客
  scope :active, -> { where(is_deleted: false) }

  # 論理削除。lock_version が一致しなければ ActiveRecord::StaleObjectError
  def soft_delete!(lock_version)
    self.lock_version = lock_version
    update!(is_deleted: true)
  end
end
