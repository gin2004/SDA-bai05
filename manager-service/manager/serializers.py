from rest_framework import serializers
from .models import Manager


class ManagerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manager
        fields = ['id', 'username', 'email', 'full_name', 'phone', 'level', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class ManagerCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = Manager
        fields = ['username', 'email', 'full_name', 'phone', 'level', 'password']

    def create(self, validated_data):
        password = validated_data.pop('password')
        manager = Manager(**validated_data)
        manager.set_password(password)
        manager.save()
        return manager


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
