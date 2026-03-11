from datetime import date, timedelta
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import ShippingMethod, Shipment
from .serializers import ShippingMethodSerializer, ShipmentSerializer, ShipmentCreateSerializer


class ShippingMethodListView(generics.ListAPIView):
    queryset = ShippingMethod.objects.filter(is_active=True)
    serializer_class = ShippingMethodSerializer
    permission_classes = [AllowAny]


class ShipmentListCreateView(generics.ListCreateAPIView):
    queryset = Shipment.objects.all().order_by('-created_at')
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ShipmentCreateSerializer
        return ShipmentSerializer

    def create(self, request, *args, **kwargs):
        serializer = ShipmentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        method = serializer.validated_data['method']
        estimated_delivery = date.today() + timedelta(days=method.estimated_days)
        shipment = Shipment.objects.create(
            order_id=serializer.validated_data['order_id'],
            method=method,
            shipping_address=serializer.validated_data['shipping_address'],
            estimated_delivery=estimated_delivery,
        )
        return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)


class ShipmentDetailView(generics.RetrieveUpdateAPIView):
    queryset = Shipment.objects.all()
    serializer_class = ShipmentSerializer
    permission_classes = [AllowAny]


@api_view(['GET'])
def shipment_by_order(request, order_id):
    shipment = get_object_or_404(Shipment, order_id=order_id)
    return Response(ShipmentSerializer(shipment).data)


@api_view(['PATCH'])
def update_shipment_status(request, pk):
    shipment = get_object_or_404(Shipment, pk=pk)
    new_status = request.data.get('status')
    valid_statuses = [s[0] for s in Shipment.STATUS_CHOICES]
    if new_status not in valid_statuses:
        return Response({'error': f"Invalid status. Choose from {valid_statuses}"}, status=status.HTTP_400_BAD_REQUEST)
    shipment.status = new_status
    shipment.save(update_fields=['status'])
    return Response(ShipmentSerializer(shipment).data)
