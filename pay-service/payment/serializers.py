from rest_framework import serializers
from .models import PaymentMethod, Payment


class PaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = ['id', 'name', 'description', 'is_active']
        read_only_fields = ['id']


class PaymentSerializer(serializers.ModelSerializer):
    method_detail = PaymentMethodSerializer(source='method', read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'order_id', 'method', 'method_detail',
            'amount', 'status', 'transaction_id', 'notes',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'transaction_id', 'created_at', 'updated_at']


class PaymentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['order_id', 'method', 'amount']
