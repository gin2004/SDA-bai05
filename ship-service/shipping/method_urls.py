from django.urls import path
from . import views

# ShippingMethod endpoints
urlpatterns = [
    path('', views.ShippingMethodListView.as_view(), name='shipping-method-list'),
]
