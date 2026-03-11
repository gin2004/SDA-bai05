from django.urls import path
from . import views

urlpatterns = [
    path('', views.create_order, name='order-create'),
    path('list/', views.OrderListView.as_view(), name='order-list'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('customer/<int:customer_id>/', views.orders_by_customer, name='orders-by-customer'),
]
