from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('Customers', views.customer_index, name='customer_index'),
    path('Customers/Create', views.customer_create, name='customer_create'),
    path('Customers/Edit/<int:customer_id>', views.customer_edit, name='customer_edit'),
    path('Customers/Delete/<int:customer_id>', views.customer_delete, name='customer_delete'),

    path('Products', views.product_index, name='product_index'),
    path('Products/Create', views.product_create, name='product_create'),
    path('Products/Edit/<int:product_id>', views.product_edit, name='product_edit'),
    path('Products/Delete/<int:product_id>', views.product_delete, name='product_delete'),

    path('Orders', views.order_index, name='order_index'),
    path('Orders/Create', views.order_create, name='order_create'),
    path('Orders/Details/<int:order_id>', views.order_details, name='order_details'),
    path('Orders/Edit/<int:order_id>', views.order_edit, name='order_edit'),
    path('Orders/Ship/<int:order_id>', views.order_ship, name='order_ship'),
    path('Orders/Cancel/<int:order_id>', views.order_cancel, name='order_cancel'),
]
