from django.contrib import admin

from .models import BusinessIdea


@admin.register(BusinessIdea)
class BusinessIdeaAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'min_budget', 'max_budget', 'demand', 'competition', 'is_custom']
    list_filter = ['category', 'is_custom']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
