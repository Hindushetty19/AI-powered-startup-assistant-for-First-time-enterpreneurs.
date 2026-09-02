from django.contrib import admin

from .models import Venture


@admin.register(Venture)
class VentureAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'idea', 'created_at']
    search_fields = ['title', 'user__username', 'user__email']
    list_filter = ['created_at']
