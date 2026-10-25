class CustomersController < ApplicationController
  def index
    @cond = { customer_code: search_param(:customer_code), customer_name: search_param(:customer_name) }

    # 入力された条件だけを絞り込みに追加する
    customers = Customer.active.order(:customer_code)
    if @cond[:customer_code].present?
      customers = customers.where("customer_code ILIKE ?", "#{escape_like(@cond[:customer_code])}%")
    end
    if @cond[:customer_name].present?
      customers = customers.where("customer_name ILIKE :name OR customer_kana ILIKE :name",
                                  name: "%#{escape_like(@cond[:customer_name])}%")
    end
    @result = Page.new(customers, params[:page])
  end

  # 登録と編集は同じ画面（edit.html.erb）
  def new
    @customer = Customer.new
    render :edit
  end

  def create
    @customer = Customer.new(customer_params)
    if @customer.save
      redirect_to customers_path, notice: "顧客「#{@customer.customer_name}」を登録しました。"
    else
      render :edit, status: :unprocessable_content
    end
  end

  def edit
    @customer = Customer.active.find(params[:id])
  end

  # 送信された lock_version が DB の値と違えば（他の利用者が先に更新していれば）StaleObjectError になる
  def update
    @customer = Customer.active.find(params[:id])
    if @customer.update(customer_params)
      redirect_to customers_path, notice: "顧客「#{@customer.customer_name}」を更新しました。"
    else
      render :edit, status: :unprocessable_content
    end
  rescue ActiveRecord::StaleObjectError
    @customer.errors.add(:base, Customer::CONCURRENCY_ERROR)
    render :edit, status: :conflict
  end

  def destroy
    customer = Customer.active.find_by(id: params[:id])
    raise ActiveRecord::StaleObjectError if customer.nil? # 既に削除されている

    customer.soft_delete!(params[:version])
    redirect_to customers_path, notice: "顧客を削除しました。"
  rescue ActiveRecord::StaleObjectError
    redirect_to customers_path, alert: Customer::CONCURRENCY_ERROR
  end

  private

  def customer_params
    params.expect(customer: [:lock_version, :customer_code, :customer_name, :customer_kana,
                             :postal_code, :address, :tel, :email])
  end
end
