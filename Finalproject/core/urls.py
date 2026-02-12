from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path("", views.dashboard, name="dashboard"),

    # Customers
    path("customers/", views.CustomerListView.as_view(), name="customers_list"),
    path("customers/new/", views.CustomerCreateView.as_view(), name="customers_create"),
    path("customers/<int:pk>/edit/", views.CustomerUpdateView.as_view(), name="customers_edit"),
    path("customers/<int:pk>/delete/", views.CustomerDeleteView.as_view(), name="customers_delete"),

    # Products
    path("products/", views.ProductListView.as_view(), name="products_list"),
    path("products/new/", views.ProductCreateView.as_view(), name="products_create"),
    path("products/<int:pk>/edit/", views.ProductUpdateView.as_view(), name="products_edit"),
    path("products/<int:pk>/delete/", views.ProductDeleteView.as_view(), name="products_delete"),

    # Orders
    path("orders/", views.OrderListView.as_view(), name="orders_list"),
    path("orders/new/", views.OrderCreateView.as_view(), name="orders_create"),
    path("orders/<int:pk>/edit/", views.OrderUpdateView.as_view(), name="orders_edit"),
    path("orders/<int:pk>/delete/", views.OrderDeleteView.as_view(), name="orders_delete"),
    path("orders/<int:pk>/", views.order_detail, name="orders_detail"),

    # AJAX
    path("ajax/products/search/", views.ajax_product_search, name="ajax_product_search"),
    path("ajax/orders/<int:order_id>/add-item/", views.ajax_add_order_item, name="ajax_add_order_item"),

    # Chart endpoints
    path("charts/sales-trend/", views.chart_sales_trend, name="chart_sales_trend"),
    path("charts/top-products/", views.chart_top_products, name="chart_top_products"),
    path("charts/orders-status/", views.chart_orders_by_status, name="chart_orders_by_status"),
    path("charts/revenue-category/", views.chart_revenue_by_category, name="chart_revenue_by_category"),
]
