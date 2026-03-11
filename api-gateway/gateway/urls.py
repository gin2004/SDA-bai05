from django.urls import path, re_path
from . import views

urlpatterns = [
    # Catch-all proxy: forward any /api/<path> to the appropriate service
    re_path(r'^(?P<path>.*)$', views.proxy_view, name='gateway-proxy'),
]
