from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='staff-register'),
    path('login/', views.login, name='staff-login'),
    path('logout/', views.logout, name='staff-logout'),
    path('me/', views.me, name='staff-me'),
    path('', views.StaffListCreateView.as_view(), name='staff-list'),
    path('<int:pk>/', views.StaffDetailView.as_view(), name='staff-detail'),
]
