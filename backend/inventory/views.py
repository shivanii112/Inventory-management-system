from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import Sum, Count, F, Case, When, DecimalField, Q
from django.db.models.functions import Coalesce
from django.db import connection
from .models import Supplier, Product, Inventory, Transaction
from .serializers import (
    SupplierSerializer, ProductSerializer, InventorySerializer, 
    TransactionSerializer, LowStockAlertSerializer, DashboardStatsSerializer,
    CategoryStatsSerializer
)

# Supplier Views
class SupplierListCreateView(generics.ListCreateAPIView):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer

class SupplierDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    lookup_field = 'supplier_id'

# Product Views
class ProductListCreateView(generics.ListCreateAPIView):
    queryset = Product.objects.select_related('supplier').all()
    serializer_class = ProductSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        category = self.request.query_params.get('category', None)
        if category:
            queryset = queryset.filter(category__icontains=category)
        return queryset

class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.select_related('supplier').all()
    serializer_class = ProductSerializer
    lookup_field = 'product_id'

# Inventory Views
class InventoryListCreateView(generics.ListCreateAPIView):
    queryset = Inventory.objects.select_related('product', 'product__supplier').all()
    serializer_class = InventorySerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        stock_status = self.request.query_params.get('status', None)
        if stock_status == 'low':
            queryset = queryset.filter(quantity_on_hand__lte=F('minimum_stock_level'))
        elif stock_status == 'out':
            queryset = queryset.filter(quantity_on_hand__lte=0)
        elif stock_status == 'overstock':
            queryset = queryset.filter(quantity_on_hand__gt=F('maximum_stock_level'))
        return queryset

class InventoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Inventory.objects.select_related('product', 'product__supplier').all()
    serializer_class = InventorySerializer
    lookup_field = 'inventory_id'

# Transaction Views
class TransactionListCreateView(generics.ListCreateAPIView):
    queryset = Transaction.objects.select_related('product').all()
    serializer_class = TransactionSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        transaction_type = self.request.query_params.get('type', None)
        if transaction_type:
            queryset = queryset.filter(transaction_type=transaction_type)
        return queryset

class TransactionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Transaction.objects.select_related('product').all()
    serializer_class = TransactionSerializer
    lookup_field = 'transaction_id'

# Low Stock Alert View
@api_view(['GET'])
def low_stock_alerts(request):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                p.product_id,
                p.name as product_name,
                p.sku,
                p.category,
                i.quantity_on_hand,
                i.minimum_stock_level,
                i.maximum_stock_level,
                (i.minimum_stock_level - i.quantity_on_hand) as shortage_quantity,
                COALESCE(s.name, '') as supplier_name,
                COALESCE(s.email, '') as supplier_email,
                COALESCE(s.phone, '') as supplier_phone,
                p.unit_price,
                (i.minimum_stock_level - i.quantity_on_hand) * p.unit_price as reorder_cost
            FROM products p
            JOIN inventory i ON p.product_id = i.product_id
            LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
            WHERE i.quantity_on_hand <= i.minimum_stock_level
            ORDER BY (i.minimum_stock_level - i.quantity_on_hand) DESC;
        """)
        
        columns = [col[0] for col in cursor.description]
        results = []
        for row in cursor.fetchall():
            results.append(dict(zip(columns, row)))
    
    serializer = LowStockAlertSerializer(results, many=True)
    return Response(serializer.data)

# Dashboard Stats View
@api_view(['GET'])
def dashboard_stats(request):
    stats = {}
    
    # Basic counts
    stats['total_products'] = Product.objects.count()
    stats['total_suppliers'] = Supplier.objects.count()
    
    # Inventory stats
    inventory_stats = Inventory.objects.aggregate(
    total_inventory_value=Coalesce(
        Sum(F('quantity_on_hand') * F('product__unit_price'), output_field=DecimalField()), 0,
        output_field=DecimalField()
    ),
    low_stock_items=Count(
        Case(When(quantity_on_hand__lte=F('minimum_stock_level'), then=1))
    ),
    out_of_stock_items=Count(
        Case(When(quantity_on_hand__lte=0, then=1))
    )
)
    stats.update(inventory_stats)
    
    # Recent transactions count (last 30 days)
    from datetime import datetime, timedelta
    thirty_days_ago = datetime.now() - timedelta(days=30)
    stats['recent_transactions'] = Transaction.objects.filter(
        transaction_date__gte=thirty_days_ago
    ).count()
    
    serializer = DashboardStatsSerializer(stats)
    return Response(serializer.data)

# Category Stats View
@api_view(['GET'])
def category_stats(request):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                p.category,
                COUNT(*) as total_products,
                SUM(CASE WHEN i.quantity_on_hand <= i.minimum_stock_level THEN 1 ELSE 0 END) as low_stock_products,
                SUM(CASE WHEN i.quantity_on_hand <= 0 THEN 1 ELSE 0 END) as out_of_stock_products,
                ROUND(AVG(i.quantity_on_hand), 2) as avg_stock_level,
                SUM(i.quantity_on_hand * p.unit_price) as total_inventory_value
            FROM products p
            JOIN inventory i ON p.product_id = i.product_id
            GROUP BY p.category
            ORDER BY low_stock_products DESC;
        """)
        
        columns = [col[0] for col in cursor.description]
        results = []
        for row in cursor.fetchall():
            results.append(dict(zip(columns, row)))
    
    serializer = CategoryStatsSerializer(results, many=True)
    return Response(serializer.data)

# Top Selling Products View
@api_view(['GET'])
def top_selling_products(request):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                p.product_id,
                p.name as product_name,
                p.category,
                SUM(CASE WHEN t.transaction_type = 'OUT' THEN t.quantity ELSE 0 END) as total_sold,
                SUM(CASE WHEN t.transaction_type = 'OUT' THEN 
                    t.quantity * COALESCE(t.unit_price, p.unit_price) ELSE 0 END) as total_revenue,
                i.quantity_on_hand as current_stock,
                i.minimum_stock_level,
                CASE 
                    WHEN i.quantity_on_hand <= i.minimum_stock_level THEN 'REORDER NEEDED'
                    ELSE 'OK'
                END as stock_status
            FROM products p
            JOIN inventory i ON p.product_id = i.product_id
            LEFT JOIN transactions t ON p.product_id = t.product_id 
            WHERE t.transaction_date >= DATE_SUB(NOW(), INTERVAL 90 DAY) OR t.transaction_date IS NULL
            GROUP BY p.product_id, p.name, p.category, i.quantity_on_hand, i.minimum_stock_level
            HAVING total_sold > 0
            ORDER BY total_sold DESC
            LIMIT 20;
        """)
        
        columns = [col[0] for col in cursor.description]
        results = []
        for row in cursor.fetchall():
            results.append(dict(zip(columns, row)))
    
    return Response(results)

# Monthly Transaction Trends
@api_view(['GET'])
def transaction_trends(request):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                DATE_FORMAT(t.transaction_date, '%%Y-%%m') as month,
                t.transaction_type,
                COUNT(*) as transaction_count,
                SUM(t.quantity) as total_quantity,
                SUM(t.quantity * COALESCE(t.unit_price, 0)) as total_value
            FROM transactions t
            WHERE t.transaction_date >= DATE_SUB(NOW(), INTERVAL 12 MONTH)
            GROUP BY DATE_FORMAT(t.transaction_date, '%%Y-%%m'), t.transaction_type
            ORDER BY month DESC, t.transaction_type;
        """)
        
        columns = [col[0] for col in cursor.description]
        results = []
        for row in cursor.fetchall():
            results.append(dict(zip(columns, row)))
    
    return Response(results)

# Stock Update View (for processing transactions)
@api_view(['POST'])
def process_transaction(request):
    try:
        product_id = request.data.get('product_id')
        transaction_type = request.data.get('transaction_type')
        quantity = int(request.data.get('quantity', 0))
        unit_price = request.data.get('unit_price')
        notes = request.data.get('notes', '')
        user_id = request.data.get('user_id', 'api_user')
        reference_number = request.data.get('reference_number', '')
        
        if not all([product_id, transaction_type, quantity]):
            return Response({
                'error': 'Missing required fields: product_id, transaction_type, quantity'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        product = Product.objects.get(product_id=product_id)
        inventory = Inventory.objects.get(product=product)
        
        # Create transaction record
        transaction = Transaction.objects.create(
            product=product,
            transaction_type=transaction_type,
            quantity=quantity,
            unit_price=unit_price,
            notes=notes,
            user_id=user_id,
            reference_number=reference_number
        )
        
        # Update inventory based on transaction type
        if transaction_type == 'IN':
            inventory.quantity_on_hand += quantity
        elif transaction_type == 'OUT':
            inventory.quantity_on_hand -= quantity
        elif transaction_type == 'ADJUSTMENT':
            inventory.quantity_on_hand += quantity  # quantity can be negative for adjustments
        
        inventory.save()
        
        serializer = TransactionSerializer(transaction)
        return Response({
            'transaction': serializer.data,
            'updated_stock': inventory.quantity_on_hand,
            'stock_status': inventory.stock_status
        }, status=status.HTTP_201_CREATED)
        
    except Product.DoesNotExist:
        return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
    except Inventory.DoesNotExist:
        return Response({'error': 'Inventory record not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)