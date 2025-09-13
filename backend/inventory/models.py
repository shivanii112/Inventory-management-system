from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal

class Supplier(models.Model):
    supplier_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    contact_person = models.CharField(max_length=255, blank=True)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(unique=True, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'suppliers'

    def __str__(self):
        return self.name


class Product(models.Model):
    product_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100)
    unit_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    supplier = models.ForeignKey(
        Supplier, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        db_column='supplier_id'
    )
    sku = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'products'

    def __str__(self):
        return f"{self.name} ({self.sku})"


class Inventory(models.Model):
    inventory_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE,
        db_column='product_id'
    )
    quantity_on_hand = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    minimum_stock_level = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    maximum_stock_level = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    location = models.CharField(max_length=255, default='Main Warehouse')
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'inventory'
        unique_together = ['product', 'location']

    @property
    def is_low_stock(self):
        return self.quantity_on_hand <= self.minimum_stock_level

    @property
    def is_out_of_stock(self):
        return self.quantity_on_hand <= 0

    @property
    def stock_status(self):
        if self.is_out_of_stock:
            return 'OUT_OF_STOCK'
        elif self.is_low_stock:
            return 'LOW_STOCK'
        elif self.quantity_on_hand > self.maximum_stock_level:
            return 'OVERSTOCK'
        else:
            return 'NORMAL'

    def __str__(self):
        return f"{self.product.name} - {self.quantity_on_hand} units"


class Transaction(models.Model):
    TRANSACTION_TYPES = [
        ('IN', 'Stock In'),
        ('OUT', 'Stock Out'),
        ('ADJUSTMENT', 'Adjustment'),
    ]

    transaction_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE,
        db_column='product_id'
    )
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    quantity = models.IntegerField()
    unit_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True
    )
    transaction_date = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    user_id = models.CharField(max_length=100, default='system')
    reference_number = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'transactions'
        ordering = ['-transaction_date']

    @property
    def total_value(self):
        if self.unit_price:
            return self.quantity * self.unit_price
        return None

    def __str__(self):
        return f"{self.transaction_type} - {self.product.name} - {self.quantity}"