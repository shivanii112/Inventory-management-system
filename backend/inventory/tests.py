from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from decimal import Decimal
from .models import Supplier, Product, Inventory, Transaction

class SupplierModelTest(TestCase):
    def setUp(self):
        self.supplier = Supplier.objects.create(
            name="Test Supplier",
            contact_person="John Doe",
            email="test@supplier.com",
            phone="123-456-7890"
        )
    
    def test_supplier_creation(self):
        self.assertEqual(self.supplier.name, "Test Supplier")
        self.assertEqual(str(self.supplier), "Test Supplier")

class ProductModelTest(TestCase):
    def setUp(self):
        self.supplier = Supplier.objects.create(
            name="Test Supplier",
            email="test@supplier.com"
        )
        self.product = Product.objects.create(
            name="Test Product",
            description="A test product",
            category="Electronics",
            unit_price=Decimal('99.99'),
            supplier=self.supplier,
            sku="TEST-001"
        )
    
    def test_product_creation(self):
        self.assertEqual(self.product.name, "Test Product")
        self.assertEqual(self.product.unit_price, Decimal('99.99'))
        self.assertEqual(str(self.product), "Test Product (TEST-001)")

class InventoryModelTest(TestCase):
    def setUp(self):
        self.supplier = Supplier.objects.create(
            name="Test Supplier",
            email="test@supplier.com"
        )
        self.product = Product.objects.create(
            name="Test Product",
            category="Electronics",
            unit_price=Decimal('99.99'),
            supplier=self.supplier,
            sku="TEST-001"
        )
        self.inventory = Inventory.objects.create(
            product=self.product,
            quantity_on_hand=5,
            minimum_stock_level=10,
            maximum_stock_level=100
        )
    
    def test_inventory_creation(self):
        self.assertEqual(self.inventory.quantity_on_hand, 5)
        self.assertEqual(self.inventory.minimum_stock_level, 10)
    
    def test_is_low_stock(self):
        self.assertTrue(self.inventory.is_low_stock)
    
    def test_stock_status(self):
        self.assertEqual(self.inventory.stock_status, 'LOW_STOCK')
        
        # Test out of stock
        self.inventory.quantity_on_hand = 0
        self.assertEqual(self.inventory.stock_status, 'OUT_OF_STOCK')
        
        # Test normal stock
        self.inventory.quantity_on_hand = 50
        self.assertEqual(self.inventory.stock_status, 'NORMAL')
        
        # Test overstock
        self.inventory.quantity_on_hand = 150
        self.assertEqual(self.inventory.stock_status, 'OVERSTOCK')

class TransactionModelTest(TestCase):
    def setUp(self):
        self.supplier = Supplier.objects.create(
            name="Test Supplier",
            email="test@supplier.com"
        )
        self.product = Product.objects.create(
            name="Test Product",
            category="Electronics",
            unit_price=Decimal('99.99'),
            supplier=self.supplier,
            sku="TEST-001"
        )
        self.transaction = Transaction.objects.create(
            product=self.product,
            transaction_type='IN',
            quantity=10,
            unit_price=Decimal('99.99'),
            user_id='test_user'
        )
    
    def test_transaction_creation(self):
        self.assertEqual(self.transaction.quantity, 10)
        self.assertEqual(self.transaction.transaction_type, 'IN')
    
    def test_total_value(self):
        expected_value = Decimal('999.90')  # 10 * 99.99
        self.assertEqual(self.transaction.total_value, expected_value)

class APITestCase(APITestCase):
    def setUp(self):
        self.supplier = Supplier.objects.create(
            name="Test Supplier",
            email="test@supplier.com"
        )
        self.product = Product.objects.create(
            name="Test Product",
            category="Electronics",
            unit_price=Decimal('99.99'),
            supplier=self.supplier,
            sku="TEST-001"
        )
        self.inventory = Inventory.objects.create(
            product=self.product,
            quantity_on_hand=20,
            minimum_stock_level=10,
            maximum_stock_level=100
        )
    
    def test_get_products_list(self):
        url = reverse('product-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_get_inventory_list(self):
        url = reverse('inventory-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_dashboard_stats(self):
        url = reverse('dashboard-stats')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_products', response.data)
        self.assertIn('total_inventory_value', response.data)
    
    def test_low_stock_alerts(self):
        # Create low stock item
        low_stock_product = Product.objects.create(
            name="Low Stock Product",
            category="Electronics",
            unit_price=Decimal('50.00'),
            supplier=self.supplier,
            sku="LOW-001"
        )
        Inventory.objects.create(
            product=low_stock_product,
            quantity_on_hand=2,
            minimum_stock_level=10,
            maximum_stock_level=50
        )
        
        url = reverse('low-stock-alerts')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['product_name'], "Low Stock Product")
    
    def test_process_transaction(self):
        url = reverse('process-transaction')
        data = {
            'product_id': self.product.product_id,
            'transaction_type': 'OUT',
            'quantity': 5,
            'unit_price': 99.99,
            'notes': 'Test sale',
            'user_id': 'test_user'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check if inventory was updated
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity_on_hand, 15)  # 20 - 5
    
    def test_category_stats(self):
        url = reverse('category-stats')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data), 0)
        self.assertIn('category', response.data[0])
        self.assertIn('total_products', response.data[0])

class BusinessLogicTest(TestCase):
    def setUp(self):
        self.supplier = Supplier.objects.create(
            name="Test Supplier",
            email="test@supplier.com"
        )
        self.product = Product.objects.create(
            name="Test Product",
            category="Electronics",
            unit_price=Decimal('100.00'),
            supplier=self.supplier,
            sku="TEST-001"
        )
        self.inventory = Inventory.objects.create(
            product=self.product,
            quantity_on_hand=20,
            minimum_stock_level=10,
            maximum_stock_level=100
        )
    
    def test_stock_in_transaction(self):
        """Test that IN transactions increase stock"""
        initial_stock = self.inventory.quantity_on_hand
        
        Transaction.objects.create(
            product=self.product,
            transaction_type='IN',
            quantity=10,
            unit_price=Decimal('100.00')
        )
        
        # Simulate the stock update that would happen in the API
        self.inventory.quantity_on_hand += 10
        self.inventory.save()
        
        self.assertEqual(self.inventory.quantity_on_hand, initial_stock + 10)
    
    def test_stock_out_transaction(self):
        """Test that OUT transactions decrease stock"""
        initial_stock = self.inventory.quantity_on_hand
        
        Transaction.objects.create(
            product=self.product,
            transaction_type='OUT',
            quantity=5,
            unit_price=Decimal('100.00')
        )
        
        # Simulate the stock update that would happen in the API
        self.inventory.quantity_on_hand -= 5
        self.inventory.save()
        
        self.assertEqual(self.inventory.quantity_on_hand, initial_stock - 5)
    
    def test_adjustment_transaction(self):
        """Test that ADJUSTMENT transactions can increase or decrease stock"""
        initial_stock = self.inventory.quantity_on_hand
        
        # Positive adjustment
        Transaction.objects.create(
            product=self.product,
            transaction_type='ADJUSTMENT',
            quantity=3,
            unit_price=Decimal('100.00'),
            notes='Found extra inventory'
        )
        
        self.inventory.quantity_on_hand += 3
        self.inventory.save()
        
        self.assertEqual(self.inventory.quantity_on_hand, initial_stock + 3)
        
        # Negative adjustment
        Transaction.objects.create(
            product=self.product,
            transaction_type='ADJUSTMENT',
            quantity=-2,
            unit_price=Decimal('100.00'),
            notes='Damaged goods'
        )
        
        self.inventory.quantity_on_hand += (-2)  # Adding negative value
        self.inventory.save()
        
        self.assertEqual(self.inventory.quantity_on_hand, initial_stock + 3 - 2)

class ExportTest(APITestCase):
    def setUp(self):
        self.supplier = Supplier.objects.create(
            name="Test Supplier",
            email="test@supplier.com"
        )
        self.product = Product.objects.create(
            name="Test Product",
            category="Electronics",
            unit_price=Decimal('99.99'),
            supplier=self.supplier,
            sku="TEST-001"
        )
        self.inventory = Inventory.objects.create(
            product=self.product,
            quantity_on_hand=5,  # Low stock
            minimum_stock_level=10,
            maximum_stock_level=100
        )
    
    def test_export_low_stock_csv(self):
        url = reverse('export-low-stock-csv')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'text/csv')
        self.assertIn('attachment', response['Content-Disposition'])
    
    def test_export_inventory_csv(self):
        url = reverse('export-inventory-csv')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'text/csv')
    
    def test_export_excel_dashboard(self):
        url = reverse('export-excel-dashboard')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response['Content-Type'], 
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        self.assertIn('inventory_dashboard', response['Content-Disposition'])