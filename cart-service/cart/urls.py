from django.urls import path
from . import views

urlpatterns = [
    path('', views.CartListCreateView.as_view(), name='cart-list'),
    path('customer/<int:customer_id>/', views.cart_by_customer, name='cart-by-customer'),
    path('<int:pk>/', views.CartDetailView.as_view(), name='cart-detail'),
    path('<int:cart_pk>/items/', views.CartItemListCreateView.as_view(), name='cartitem-list'),
    path('<int:cart_pk>/items/<int:item_pk>/', views.CartItemDetailView.as_view(), name='cartitem-detail'),
]
