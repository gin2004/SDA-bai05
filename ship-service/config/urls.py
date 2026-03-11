from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/shipping-methods/', include('shipping.method_urls')),
    path('api/shipments/', include('shipping.urls')),
]
