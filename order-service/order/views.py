import logging
import requests
from django.conf import settings
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderCreateSerializer

logger = logging.getLogger(__name__)


def _get(url, timeout=5):
    try:
        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as exc:
        logger.error("GET %s failed: %s", url, exc)
        return None


def _post(url, payload, timeout=5):
    try:
        r = requests.post(url, json=payload, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as exc:
        logger.error("POST %s failed: %s", url, exc)
        return None


@api_view(['POST'])
def create_order(request):
    """
    Tạo đơn hàng từ giỏ hàng:
    1. Lấy thông tin cart từ cart-service
    2. Tạo Order + OrderItem
    3. Gọi pay-service tạo Payment
    4. Gọi ship-service tạo Shipment
    5. Giảm stock mỗi sách trên book-service
    """
    serializer = OrderCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    # 1. Lấy cart
    cart_url = f"{settings.CART_SERVICE_URL}/api/carts/{data['cart_id']}/"
    cart = _get(cart_url)
    if not cart:
        return Response({'error': 'Cannot fetch cart from cart-service'}, status=status.HTTP_502_BAD_GATEWAY)
    cart_items = cart.get('items', [])
    if not cart_items:
        return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)

    total_amount = sum(
        float(item['unit_price']) * item['quantity'] for item in cart_items
    )

    # 2. Tạo Order
    order = Order.objects.create(
        customer_id=data['customer_id'],
        cart_id=data['cart_id'],
        total_amount=total_amount,
        shipping_address=data['shipping_address'],
        payment_method_id=data['payment_method_id'],
        shipping_method_id=data['shipping_method_id'],
        notes=data.get('notes', ''),
        status='pending',
    )

    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            book_id=item['book_id'],
            book_title=item.get('book_title', ''),
            quantity=item['quantity'],
            unit_price=item['unit_price'],
        )

    # 3. Gọi pay-service
    pay_payload = {
        'order_id': order.id,
        'method': data['payment_method_id'],
        'amount': str(total_amount),
    }
    payment_data = _post(f"{settings.PAY_SERVICE_URL}/api/payments/", pay_payload)
    if payment_data:
        order.payment_id = payment_data.get('id')

    # 4. Gọi ship-service
    ship_payload = {
        'order_id': order.id,
        'method': data['shipping_method_id'],
        'shipping_address': data['shipping_address'],
    }
    shipment_data = _post(f"{settings.SHIP_SERVICE_URL}/api/shipments/", ship_payload)
    if shipment_data:
        order.shipment_id = shipment_data.get('id')

    order.status = 'confirmed'
    order.save(update_fields=['status', 'payment_id', 'shipment_id'])

    # 5. Giảm stock từng sách
    for item in cart_items:
        _post(
            f"{settings.BOOK_SERVICE_URL}/api/books/{item['book_id']}/decrement-stock/",
            {'quantity': item['quantity']},
        )

    return Response({
        'order': OrderSerializer(order).data,
        'payment': payment_data,
        'shipment': shipment_data,
    }, status=status.HTTP_201_CREATED)


class OrderListView(generics.ListAPIView):
    queryset = Order.objects.all().order_by('-created_at')
    serializer_class = OrderSerializer
    permission_classes = [AllowAny]


class OrderDetailView(generics.RetrieveUpdateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [AllowAny]


@api_view(['GET'])
def orders_by_customer(request, customer_id):
    orders = Order.objects.filter(customer_id=customer_id).order_by('-created_at')
    return Response(OrderSerializer(orders, many=True).data)
