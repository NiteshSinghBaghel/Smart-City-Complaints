from django.contrib import admin

from .models import Complaint


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    """Admin configuration for managing complaints in Django's built-in admin."""

    list_display = ('id', 'user', 'category', 'location', 'status', 'created_at')
    list_filter = ('status', 'category', 'created_at')
    search_fields = ('user__username', 'user__email', 'location', 'description')
    readonly_fields = ('created_at',)
