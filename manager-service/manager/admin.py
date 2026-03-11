from django.contrib import admin
from .models import Manager


@admin.register(Manager)
class ManagerAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'full_name', 'level', 'is_active', 'created_at']
    list_filter = ['level', 'is_active']
    search_fields = ['username', 'email', 'full_name']
    readonly_fields = ['created_at', 'updated_at']
