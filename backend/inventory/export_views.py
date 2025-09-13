from django.http import HttpResponse, JsonResponse
from rest_framework.decorators import api_view
from .excel_reports import generate_excel_dashboard
from django.db import connection
import csv
import json
from datetime import datetime

@api_view(['GET'])
def export_excel_dashboard(request):
    """Export complete Excel dashboard with multiple sheets and charts"""
    try:
        return generate_excel_dashboard()
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@api_view(['GET'])
def export_low_stock_csv(request):
    """Export low stock items as CSV"""
    try:
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="low_stock_report_{datetime.now().strftime("%Y%m%d")}.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Product Name', 'SKU', 'Category', 'Current Stock', 'Minimum Level', 
                        'Shortage', 'Supplier', 'Unit Price', 'Reorder Cost'])
        
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    p.name,
                    p.sku,
                    p.category,
                    i.quantity_on_hand,
                    i.minimum_stock_level,
                    (i.minimum_stock_level - i.quantity_on_hand) as shortage_quantity,
                    COALESCE(s.name, 'No Supplier') as supplier_name,
                    p.unit_price,
                    (i.minimum_stock_level - i.quantity_on_hand) * p.unit_price as reorder_cost
                FROM products p
                JOIN inventory i ON p.product_id = i.product_id
                LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
                WHERE i.quantity_on_hand <= i.minimum_stock_level
                ORDER BY (i.minimum_stock_level - i.quantity_on_hand) DESC;
            """)
            
            for row in cursor.fetchall():
                writer.writerow(row)
        
        return response
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@api_view(['GET'])
def export_inventory_csv(request):
    """Export complete inventory as CSV"""
    try:
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="inventory_report_{datetime.now().strftime("%Y%m%d")}.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Product Name', 'SKU', 'Category', 'Current Stock', 'Min Level', 
                        'Max Level', 'Location', 'Unit Price', 'Total Value', 'Supplier', 'Stock Status'])
        
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    p.name,
                    p.sku,
                    p.category,
                    i.quantity_on_hand,
                    i.minimum_stock_level,
                    i.maximum_stock_level,
                    i.location,
                    p.unit_price,
                    (i.quantity_on_hand * p.unit_price) as total_value,
                    COALESCE(s.name, 'No Supplier') as supplier_name,
                    CASE 
                        WHEN i.quantity_on_hand <= 0 THEN 'OUT_OF_STOCK'
                        WHEN i.quantity_on_hand <= i.minimum_stock_level THEN 'LOW_STOCK'
                        WHEN i.quantity_on_hand > i.maximum_stock_level THEN 'OVERSTOCK'
                        ELSE 'NORMAL'
                    END as stock_status
                FROM products p
                JOIN inventory i ON p.product_id = i.product_id
                LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
                ORDER BY p.category, p.name;
            """)
            
            for row in cursor.fetchall():
                writer.writerow(row)
        
        return response
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@api_view(['GET'])
def export_transactions_csv(request):
    """Export transactions as CSV"""
    try:
        # Get date range from query parameters
        days = int(request.GET.get('days', 30))
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="transactions_report_{datetime.now().strftime("%Y%m%d")}.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Date', 'Product Name', 'SKU', 'Transaction Type', 'Quantity', 
                        'Unit Price', 'Total Value', 'User', 'Reference Number', 'Notes'])
        
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    t.transaction_date,
                    p.name,
                    p.sku,
                    t.transaction_type,
                    t.quantity,
                    t.unit_price,
                    (t.quantity * COALESCE(t.unit_price, 0)) as total_value,
                    t.user_id,
                    t.reference_number,
                    t.notes
                FROM transactions t
                JOIN products p ON t.product_id = p.product_id
                WHERE t.transaction_date >= DATE_SUB(NOW(), INTERVAL %s DAY)
                ORDER BY t.transaction_date DESC;
            """, [days])
            
            for row in cursor.fetchall():
                writer.writerow(row)
        
        return response
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@api_view(['GET'])
def export_suppliers_csv(request):
    """Export suppliers with their product counts as CSV"""
    try:
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="suppliers_report_{datetime.now().strftime("%Y%m%d")}.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Supplier Name', 'Contact Person', 'Email', 'Phone', 'Address', 
                        'Products Count', 'Total Inventory Value', 'Low Stock Items'])
        
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    s.name,
                    s.contact_person,
                    s.email,
                    s.phone,
                    s.address,
                    COUNT(DISTINCT p.product_id) as product_count,
                    SUM(i.quantity_on_hand * p.unit_price) as inventory_value,
                    SUM(CASE WHEN i.quantity_on_hand <= i.minimum_stock_level THEN 1 ELSE 0 END) as low_stock_items
                FROM suppliers s
                LEFT JOIN products p ON s.supplier_id = p.supplier_id
                LEFT JOIN inventory i ON p.product_id = i.product_id
                GROUP BY s.supplier_id, s.name, s.contact_person, s.email, s.phone, s.address
                ORDER BY inventory_value DESC;
            """)
            
            for row in cursor.fetchall():
                writer.writerow(row)
        
        return response
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)