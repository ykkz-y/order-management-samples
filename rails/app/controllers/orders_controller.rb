class OrdersController < ApplicationController
  before_action :set_order, only: [:show, :edit, :update, :ship, :cancel]
  before_action :require_editable, only: [:edit, :update]

  def index
    status = Integer(search_param(:status), exception: false)
    @cond = {
      order_no: search_param(:order_no),
      customer_id: search_param(:customer_id).to_i,
      order_date_from: search_date(:order_date_from),
      order_date_to: search_date(:order_date_to),
      status: (status if Order.statuses.value?(status))
    }

    # 入力された条件だけを絞り込みに追加する
    orders = Order.includes(:customer).order(order_date: :desc, id: :desc)
    orders = orders.where("order_no ILIKE ?", "%#{escape_like(@cond[:order_no])}%") if @cond[:order_no].present?
    orders = orders.where(customer_id: @cond[:customer_id]) if @cond[:customer_id].positive?
    orders = orders.where(order_date: @cond[:order_date_from]..) if @cond[:order_date_from]
    orders = orders.where(order_date: ..@cond[:order_date_to]) if @cond[:order_date_to]
    orders = orders.where(status: @cond[:status]) if @cond[:status]

    @customers = Customer.active.order(:customer_code)
    @result = Page.new(orders, params[:page])
  end

  def show
  end

  # 登録と変更は同じ画面（edit.html.erb）
  def new
    @order = Order.new(order_date: Date.current)
    render_edit
  end

  def create
    @order = Order.new(order_params)
    @order.replace_details(detail_params)
    if @order.save # ヘッダと明細を 1 トランザクションで登録する
      redirect_to order_path(@order), notice: "受注を登録しました。"
    else
      render_edit status: :unprocessable_content
    end
  end

  def edit
    render_edit
  end

  # 明細は全件入れ替え。lock_version が DB の値と違えば StaleObjectError になる
  def update
    @order.assign_attributes(order_params)
    @order.replace_details(detail_params)
    if @order.save
      redirect_to order_path(@order), notice: "受注を更新しました。"
    else
      render_edit status: :unprocessable_content
    end
  rescue ActiveRecord::StaleObjectError
    @order.errors.add(:base, Order::CONCURRENCY_ERROR)
    render_edit status: :conflict
  end

  def ship
    change_status("出荷済にしました。") { @order.ship!(params[:version]) }
  end

  def cancel
    change_status("受注をキャンセルしました。") { @order.cancel!(params[:version]) }
  end

  private

  def set_order
    @order = Order.includes(:customer, details: :product).find(params[:id])
  end

  def require_editable
    redirect_to order_path(@order), alert: "#{@order.status_label}の受注は変更できません。" unless @order.editable?
  end

  def change_status(message)
    yield
    redirect_to order_path(@order), notice: message
  rescue ActiveRecord::StaleObjectError
    redirect_to order_path(@order), alert: Order::CONCURRENCY_ERROR
  end

  def order_params
    params.expect(order: [:lock_version, :order_date, :customer_id, :remarks])
  end

  # 明細は details[0][product_id] の形で送信される。商品が選択されていない行は登録しない
  def detail_params
    posted_rows.filter_map do |row|
      row.slice(:product_id, :unit_price, :quantity) if row[:product_id].present?
    end
  end

  def posted_rows
    params.fetch(:details, {}).each_pair.sort_by { |index, _row| index.to_i }
          .map { |_index, row| row.permit(:product_id, :unit_price, :quantity) }
  end

  # 入力画面を表示する。明細の欄は、入力エラーのときは送信された内容をそのまま表示する
  def render_edit(status: :ok)
    @rows = if request.post?
              posted_rows.map(&:to_h)
            else
              @order.details.map { |d| { "product_id" => d.product_id, "unit_price" => d.unit_price.to_i, "quantity" => d.quantity } }
            end
    @rows = [{ "product_id" => nil, "unit_price" => 0, "quantity" => 1 }] if @rows.empty?
    # 入力エラーを画面の項目順（明細は行番号順）に、項目ごとに 1 件ずつ並べる
    @messages = @order.errors.group_by(&:attribute).map { |_attribute, errors| errors.first.message }
    @customers = Customer.active.order(:customer_code)
    @products = Product.active.order(:product_code)
    render :edit, status:
  end

  # yyyy-MM-dd 形式の日付。不正な値は nil
  def search_date(key)
    Date.strptime(search_param(key), "%Y-%m-%d")
  rescue Date::Error
    nil
  end
end
