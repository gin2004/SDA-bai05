from django.urls import path
from . import views

urlpatterns = [
    path('', views.RatingListCreateView.as_view(), name='rating-list'),
    path('<int:pk>/', views.RatingDetailView.as_view(), name='rating-detail'),
    path('book/<int:book_id>/', views.ratings_by_book, name='ratings-by-book'),
    path('customer/<int:customer_id>/', views.ratings_by_customer, name='ratings-by-customer'),
]
