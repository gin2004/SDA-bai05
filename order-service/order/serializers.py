from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'book_id', 'book_title', 'quantity', 'unit_price', 'subtotal']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'customer_id', 'cart_id', 'status',
            'total_amount', 'shipping_address',
            'payment_method_id', 'shipping_method_id',
            'payment_id', 'shipment_id', 'notes',
            'items', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class OrderCreateSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    cart_id = serializers.IntegerField()
    payment_method_id = serializers.IntegerField()
    shipping_method_id = serializers.IntegerField()
    shipping_address = serializers.CharField()
    notes = serializers.CharField(required=False, default='')
