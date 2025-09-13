from django.contrib import admin
from .models import Supplier, Product, Inventory, Transaction

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_person', 'email', 'phone', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'email', 'contact_person']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'sku', 'category', 'unit_price', 'supplier', 'created_at']
    list_filter = ['category', 'supplier', 'created_at']
    search_fields = ['name', 'sku', 'description']

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ['product', 'quantity_on_hand', 'minimum_stock_level', 'maximum_stock_level', 'location', 'stock_status']
    list_filter = ['location', 'last_updated']
    search_fields = ['product__name', 'product__sku']
    
    def stock_status(self, obj):
        return obj.stock_status
    stock_status.short_description = 'Stock Status'

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['product', 'transaction_type', 'quantity', 'unit_price', 'transaction_date', 'user_id']
    list_filter = ['transaction_type', 'transaction_date', 'user_id']
    search_fields = ['product__name', 'product__sku', 'reference_number']
    date_hierarchy = 'transaction_date'