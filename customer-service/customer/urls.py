from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='customer-register'),
    path('login/', views.login, name='customer-login'),
    path('logout/', views.logout, name='customer-logout'),
    path('me/', views.me, name='customer-me'),
    path('', views.CustomerListView.as_view(), name='customer-list'),
    path('<int:pk>/', views.CustomerDetailView.as_view(), name='customer-detail'),
]
