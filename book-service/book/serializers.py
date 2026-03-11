from rest_framework import serializers
from .models import Book


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = [
            'id', 'title', 'author', 'isbn', 'price', 'stock',
            'category_id', 'description', 'cover_image',
            'publisher', 'published_year', 'is_available',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class BookStockUpdateSerializer(serializers.Serializer):
    """Used internally by order-service to decrement stock."""
    quantity = serializers.IntegerField(min_value=1)
