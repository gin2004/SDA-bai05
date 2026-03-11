from django.urls import path
from . import views

# Shipment endpoints
urlpatterns = [
    path('', views.ShipmentListCreateView.as_view(), name='shipment-list'),
    path('<int:pk>/', views.ShipmentDetailView.as_view(), name='shipment-detail'),
    path('<int:pk>/status/', views.update_shipment_status, name='shipment-status'),
    path('order/<int:order_id>/', views.shipment_by_order, name='shipment-by-order'),
]
