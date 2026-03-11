from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.db.models import Avg
from .models import Rating
from .serializers import RatingSerializer


class RatingListCreateView(generics.ListCreateAPIView):
    queryset = Rating.objects.all().order_by('-created_at')
    serializer_class = RatingSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        # Upsert: nếu khách đã đánh giá sách này thì cập nhật
        customer_id = request.data.get('customer_id')
        book_id = request.data.get('book_id')
        existing = Rating.objects.filter(customer_id=customer_id, book_id=book_id).first()
        if existing:
            serializer = RatingSerializer(existing, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return super().create(request, *args, **kwargs)


class RatingDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Rating.objects.all()
    serializer_class = RatingSerializer
    permission_classes = [AllowAny]


@api_view(['GET'])
def ratings_by_book(request, book_id):
    ratings = Rating.objects.filter(book_id=book_id).order_by('-created_at')
    avg = ratings.aggregate(avg=Avg('rating'))['avg']
    return Response({
        'book_id': book_id,
        'average_rating': round(avg, 2) if avg else None,
        'total_ratings': ratings.count(),
        'ratings': RatingSerializer(ratings, many=True).data,
    })


@api_view(['GET'])
def ratings_by_customer(request, customer_id):
    ratings = Rating.objects.filter(customer_id=customer_id).order_by('-created_at')
    return Response(RatingSerializer(ratings, many=True).data)
