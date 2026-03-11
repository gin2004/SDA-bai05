from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import PaymentMethod, Payment
from .serializers import PaymentMethodSerializer, PaymentSerializer, PaymentCreateSerializer


class PaymentMethodListView(generics.ListAPIView):
    queryset = PaymentMethod.objects.filter(is_active=True)
    serializer_class = PaymentMethodSerializer
    permission_classes = [AllowAny]


class PaymentListCreateView(generics.ListCreateAPIView):
    queryset = Payment.objects.all().order_by('-created_at')
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PaymentCreateSerializer
        return PaymentSerializer

    def create(self, request, *args, **kwargs):
        serializer = PaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Simulate payment processing: mark as completed immediately (demo)
        payment = Payment.objects.create(
            order_id=serializer.validated_data['order_id'],
            method=serializer.validated_data['method'],
            amount=serializer.validated_data['amount'],
            status='completed',
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class PaymentDetailView(generics.RetrieveUpdateAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [AllowAny]


@api_view(['GET'])
def payment_by_order(request, order_id):
    payment = get_object_or_404(Payment, order_id=order_id)
    return Response(PaymentSerializer(payment).data)


@api_view(['PATCH'])
def update_payment_status(request, pk):
    payment = get_object_or_404(Payment, pk=pk)
    new_status = request.data.get('status')
    valid_statuses = [s[0] for s in Payment.STATUS_CHOICES]
    if new_status not in valid_statuses:
        return Response({'error': f"Invalid status. Choose from {valid_statuses}"}, status=status.HTTP_400_BAD_REQUEST)
    payment.status = new_status
    payment.save(update_fields=['status'])
    return Response(PaymentSerializer(payment).data)
