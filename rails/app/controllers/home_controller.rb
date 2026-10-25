class HomeController < ApplicationController
  def index
    @summary = Order.dashboard_summary
    @recent_orders = Order.includes(:customer).order(id: :desc).limit(5)
  end
end
