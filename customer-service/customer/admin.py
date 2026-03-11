from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'full_name', 'phone', 'cart_id', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['username', 'email', 'full_name', 'phone']
    readonly_fields = ['created_at', 'updated_at', 'cart_id']
