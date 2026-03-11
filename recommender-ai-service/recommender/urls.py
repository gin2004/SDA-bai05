from django.urls import path
from . import views

urlpatterns = [
    path('<int:customer_id>/', views.recommend, name='recommendations'),
]
