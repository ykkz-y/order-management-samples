class ProductsController < ApplicationController
  def index
    @cond = { product_code: search_param(:product_code), product_name: search_param(:product_name),
              category: search_param(:category) }

    # 入力された条件だけを絞り込みに追加する
    products = Product.active.order(:product_code)
    if @cond[:product_code].present?
      products = products.where("product_code ILIKE ?", "#{escape_like(@cond[:product_code])}%")
    end
    if @cond[:product_name].present?
      products = products.where("product_name ILIKE ?", "%#{escape_like(@cond[:product_name])}%")
    end
    products = products.where(category: @cond[:category]) if @cond[:category].present?

    @categories = Product.active.where.not(category: nil).distinct.order(:category).pluck(:category)
    @result = Page.new(products, params[:page])
  end

  # 登録と編集は同じ画面（edit.html.erb）
  def new
    @product = Product.new(unit_price: 0)
    render :edit
  end

  def create
    @product = Product.new(product_params)
    if @product.save
      redirect_to products_path, notice: "商品「#{@product.product_name}」を登録しました。"
    else
      render :edit, status: :unprocessable_content
    end
  end

  def edit
    @product = Product.active.find(params[:id])
  end

  # 送信された lock_version が DB の値と違えば（他の利用者が先に更新していれば）StaleObjectError になる
  def update
    @product = Product.active.find(params[:id])
    if @product.update(product_params)
      redirect_to products_path, notice: "商品「#{@product.product_name}」を更新しました。"
    else
      render :edit, status: :unprocessable_content
    end
  rescue ActiveRecord::StaleObjectError
    @product.errors.add(:base, Product::CONCURRENCY_ERROR)
    render :edit, status: :conflict
  end

  def destroy
    product = Product.active.find_by(id: params[:id])
    raise ActiveRecord::StaleObjectError if product.nil? # 既に削除されている

    product.soft_delete!(params[:version])
    redirect_to products_path, notice: "商品を削除しました。"
  rescue ActiveRecord::StaleObjectError
    redirect_to products_path, alert: Product::CONCURRENCY_ERROR
  end

  private

  def product_params
    params.expect(product: [:lock_version, :product_code, :product_name, :category, :unit_price])
  end
end
