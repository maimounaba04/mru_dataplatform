from django.contrib import admin
from .models import Asset, Price

@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'category')
    list_filter = ('category',)
    search_fields = ('code', 'name')

@admin.register(Price)
class PriceAdmin(admin.ModelAdmin):
    list_display = ('asset', 'date', 'value_mru')
    list_filter = ('asset', 'date')
    date_hierarchy = 'date'
    # This allows you to "CRUD" (Create/Update/Delete) prices manually for testing