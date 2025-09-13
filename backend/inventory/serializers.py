from rest_framework import serializers
from .models import Supplier, Product, Inventory, Transaction

class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'

class ProductSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    supplier_email = serializers.CharField(source='supplier.email', read_only=True)
    
    class Meta:
        model = Product
        fields = '__all__'

class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    product_category = serializers.CharField(source='product.category', read_only=True)
    unit_price = serializers.CharField(source='product.unit_price', read_only=True)
    stock_status = serializers.CharField(read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    is_out_of_stock = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Inventory
        fields = '__all__'

class TransactionSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    total_value = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    
    class Meta:
        model = Transaction
        fields = '__all__'

class LowStockAlertSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    product_name = serializers.CharField()
    sku = serializers.CharField()
    category = serializers.CharField()
    quantity_on_hand = serializers.IntegerField()
    minimum_stock_level = serializers.IntegerField()
    maximum_stock_level = serializers.IntegerField()
    shortage_quantity = serializers.IntegerField()
    supplier_name = serializers.CharField()
    supplier_email = serializers.EmailField()
    supplier_phone = serializers.CharField()
    unit_price = serializers.DecimalField(max_digits=10, decimal_places=2)
    reorder_cost = serializers.DecimalField(max_digits=12, decimal_places=2)

class DashboardStatsSerializer(serializers.Serializer):
    total_products = serializers.IntegerField()
    total_inventory_value = serializers.DecimalField(max_digits=15, decimal_places=2)
    low_stock_items = serializers.IntegerField()
    out_of_stock_items = serializers.IntegerField()
    total_suppliers = serializers.IntegerField()
    recent_transactions = serializers.IntegerField()

class CategoryStatsSerializer(serializers.Serializer):
    category = serializers.CharField()
    total_products = serializers.IntegerField()
    low_stock_products = serializers.IntegerField()
    out_of_stock_products = serializers.IntegerField()
    avg_stock_level = serializers.DecimalField(max_digits=10, decimal_places=2)
    total_inventory_value = serializers.DecimalField(max_digits=15, decimal_places=2)