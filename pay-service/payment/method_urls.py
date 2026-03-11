from django.urls import path
from . import views

# PaymentMethod endpoints
urlpatterns = [
    path('', views.PaymentMethodListView.as_view(), name='payment-method-list'),
]
