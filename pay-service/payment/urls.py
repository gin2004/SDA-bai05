from django.urls import path
from . import views

# Payment endpoints
urlpatterns = [
    path('', views.PaymentListCreateView.as_view(), name='payment-list'),
    path('<int:pk>/', views.PaymentDetailView.as_view(), name='payment-detail'),
    path('<int:pk>/status/', views.update_payment_status, name='payment-status'),
    path('order/<int:order_id>/', views.payment_by_order, name='payment-by-order'),
]
