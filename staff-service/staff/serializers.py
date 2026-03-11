from rest_framework import serializers
from .models import Staff


class StaffSerializer(serializers.ModelSerializer):
    class Meta:
        model = Staff
        fields = ['id', 'username', 'email', 'full_name', 'phone', 'department', 'role', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class StaffCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = Staff
        fields = ['username', 'email', 'full_name', 'phone', 'department', 'role', 'password']

    def create(self, validated_data):
        password = validated_data.pop('password')
        staff = Staff(**validated_data)
        staff.set_password(password)
        staff.save()
        return staff


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
