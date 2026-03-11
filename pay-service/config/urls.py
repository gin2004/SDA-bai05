from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/payment-methods/', include('payment.method_urls')),
    path('api/payments/', include('payment.urls')),
]
