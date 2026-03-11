from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='manager-register'),
    path('login/', views.login, name='manager-login'),
    path('logout/', views.logout, name='manager-logout'),
    path('me/', views.me, name='manager-me'),
    path('', views.ManagerListCreateView.as_view(), name='manager-list'),
    path('<int:pk>/', views.ManagerDetailView.as_view(), name='manager-detail'),
]
