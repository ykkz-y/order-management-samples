# URL は他の版と同じ（/Customers、/Customers/Edit/1 など）。
# Rails 標準の resources（/customers/1/edit）ではなく、1 つずつ定義している
Rails.application.routes.draw do
  root "home#index"

  id = { id: /\d+/ }

  # 顧客マスタ・商品マスタ（同じ形の URL）
  { "Customers" => "customer", "Products" => "product" }.each do |path, name|
    controller = name.pluralize
    get  path,                 to: "#{controller}#index",   as: controller
    get  "#{path}/Create",     to: "#{controller}#new",     as: "new_#{name}"
    post "#{path}/Create",     to: "#{controller}#create",  as: "create_#{name}"
    get  "#{path}/Edit/:id",   to: "#{controller}#edit",    as: "edit_#{name}", constraints: id
    post "#{path}/Edit/:id",   to: "#{controller}#update",  as: "update_#{name}", constraints: id
    post "#{path}/Delete/:id", to: "#{controller}#destroy", as: "delete_#{name}", constraints: id
  end

  # 受注
  get  "Orders",             to: "orders#index",  as: :orders
  get  "Orders/Create",      to: "orders#new",    as: :new_order
  post "Orders/Create",      to: "orders#create", as: :create_order
  get  "Orders/Details/:id", to: "orders#show",   as: :order, constraints: id
  get  "Orders/Edit/:id",    to: "orders#edit",   as: :edit_order, constraints: id
  post "Orders/Edit/:id",    to: "orders#update", as: :update_order, constraints: id
  post "Orders/Ship/:id",    to: "orders#ship",   as: :ship_order, constraints: id
  post "Orders/Cancel/:id",  to: "orders#cancel", as: :cancel_order, constraints: id
end
