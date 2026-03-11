from django.urls import path
from . import views

urlpatterns = [
    path('', views.BookListCreateView.as_view(), name='book-list'),
    path('<int:pk>/', views.BookDetailView.as_view(), name='book-detail'),
    path('<int:pk>/decrement-stock/', views.decrement_stock, name='book-decrement-stock'),
    path('category/<int:category_id>/', views.books_by_category, name='books-by-category'),
]
