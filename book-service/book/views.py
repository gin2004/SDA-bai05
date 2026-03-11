from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Book
from .serializers import BookSerializer, BookStockUpdateSerializer


class BookListCreateView(generics.ListCreateAPIView):
    serializer_class = BookSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Book.objects.all().order_by('-created_at')
        category_id = self.request.query_params.get('category_id')
        search = self.request.query_params.get('search')
        if category_id:
            qs = qs.filter(category_id=category_id)
        if search:
            qs = qs.filter(title__icontains=search) | qs.filter(author__icontains=search)
        return qs


class BookDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [AllowAny]


@api_view(['POST'])
def decrement_stock(request, pk):
    """
    Internal endpoint called by order-service to reduce stock after order.
    """
    book = get_object_or_404(Book, pk=pk)
    serializer = BookStockUpdateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    quantity = serializer.validated_data['quantity']
    if book.stock < quantity:
        return Response({'error': 'Insufficient stock'}, status=status.HTTP_400_BAD_REQUEST)
    book.stock -= quantity
    if book.stock == 0:
        book.is_available = False
    book.save(update_fields=['stock', 'is_available'])
    return Response(BookSerializer(book).data)


@api_view(['GET'])
def books_by_category(request, category_id):
    books = Book.objects.filter(category_id=category_id, is_available=True)
    serializer = BookSerializer(books, many=True)
    return Response(serializer.data)
