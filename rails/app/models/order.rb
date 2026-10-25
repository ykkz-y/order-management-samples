# 受注（ヘッダ）。明細の保存・金額計算・採番もこのモデルが受け持つ
class Order < ApplicationRecord
  TAX_RATE_PERCENT = 10
  STATUS_LABELS = { "received" => "受注", "shipped" => "出荷済", "cancelled" => "キャンセル" }.freeze

  enum :status, { received: 0, shipped: 1, cancelled: 9 }

  belongs_to :customer, optional: true # 未選択のときのメッセージは下の validates で出す

  normalizes :remarks, with: ->(value) { value.strip.presence }

  validates :order_date, presence: { message: "受注日を入力してください。" }
  validates :customer_id, presence: { message: "顧客を選択してください。" }
  validates :remarks, length: { maximum: 500, message: "備考は500文字以内で入力してください。" }
  validate :details_must_exist

  # 明細。autosave で受注と一緒に保存し、index_errors で明細のエラーに行番号を付ける。
  # 明細のエラーをヘッダのエラーの後に並べるため、validates の後に書いている
  has_many :details, -> { order(:row_no) }, class_name: "OrderDetail", inverse_of: :order,
                                             autosave: true, index_errors: true

  before_save :calculate_amounts
  before_create :assign_order_no

  # 変更・出荷・キャンセルができるのは「受注」状態のものだけ
  def editable? = received?

  def status_label = STATUS_LABELS[status]

  # 明細を入れ替える（既存の明細は保存時に削除される）
  def replace_details(rows)
    details.each(&:mark_for_destruction)
    rows.each { |row| details.build(row) }
  end

  def ship!(lock_version) = change_status!(lock_version, :shipped)

  def cancel!(lock_version) = change_status!(lock_version, :cancelled)

  # トップ画面の集計（キャンセル分は当月実績から除外）
  def self.dashboard_summary
    monthly = where(order_date: Date.current.all_month).where.not(status: :cancelled)
    {
      monthly_order_count: monthly.count,
      monthly_total_amount: monthly.sum(:total_amount),
      unshipped_count: received.count,
      customer_count: Customer.active.count,
      product_count: Product.active.count
    }
  end

  private

  def current_details = details.reject(&:marked_for_destruction?)

  def details_must_exist
    errors.add(:base, "明細を1行以上入力してください。") if current_details.empty?
  end

  # 明細に行番号と金額を振り、ヘッダの金額を計算する（消費税は円未満切り捨て）
  def calculate_amounts
    current_details.each.with_index(1) do |detail, row_no|
      detail.row_no = row_no
      detail.amount = detail.unit_price * detail.quantity
    end
    self.sub_total = current_details.sum(&:amount)
    self.tax_amount = (sub_total * TAX_RATE_PERCENT / 100).floor
    self.total_amount = sub_total + tax_amount
  end

  # 受注番号を採番する（ORD-yyyyMMdd-00001）。連番は採番用テーブル order_no_sequences の id
  def assign_order_no
    seq = OrderNoSequence.create!.id
    self.order_no = format("ORD-%s-%05d", order_date.strftime("%Y%m%d"), seq % 100_000)
  end

  # 「受注」状態でなければ、他の利用者が先に出荷・キャンセルしている
  def change_status!(lock_version, status)
    raise ActiveRecord::StaleObjectError unless received?

    self.lock_version = lock_version
    update!(status:)
  end
end
