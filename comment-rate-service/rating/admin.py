from django.contrib import admin
from .models import Rating


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer_id', 'book_id', 'rating', 'created_at']
    list_filter = ['rating']
    search_fields = ['customer_id', 'book_id']
