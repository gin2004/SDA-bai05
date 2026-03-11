from rest_framework import serializers
from .models import ShippingMethod, Shipment


class ShippingMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingMethod
        fields = ['id', 'name', 'description', 'cost', 'estimated_days', 'is_active']
        read_only_fields = ['id']


class ShipmentSerializer(serializers.ModelSerializer):
    method_detail = ShippingMethodSerializer(source='method', read_only=True)

    class Meta:
        model = Shipment
        fields = [
            'id', 'order_id', 'method', 'method_detail',
            'shipping_address', 'status', 'tracking_number',
            'estimated_delivery', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'tracking_number', 'created_at', 'updated_at']


class ShipmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = ['order_id', 'method', 'shipping_address']
