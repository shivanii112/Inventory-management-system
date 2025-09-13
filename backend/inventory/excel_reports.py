import pandas as pd
import xlsxwriter
from django.db import connection
from django.http import HttpResponse
from io import BytesIO
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import tempfile
import os

class ExcelDashboardGenerator:
    """
    Generate Excel dashboards with multiple sheets and visualizations
    """
    
    def __init__(self):
        self.workbook = None
        self.worksheet = None
        
    def generate_complete_dashboard(self):
        """
        Generate complete Excel dashboard with 5+ visualization charts
        """
        # Create a BytesIO buffer to hold the Excel file
        buffer = BytesIO()
        
        # Create workbook and worksheets
        self.workbook = xlsxwriter.Workbook(buffer, {'in_memory': True})
        
        # Add formats
        header_format = self.workbook.add_format({
            'bold': True,
            'font_size': 14,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'align': 'center',
            'valign': 'vcenter',
            'border': 1
        })
        
        title_format = self.workbook.add_format({
            'bold': True,
            'font_size': 18,
            'bg_color': '#2F5597',
            'font_color': 'white',
            'align': 'center',
            'valign': 'vcenter'
        })
        
        data_format = self.workbook.add_format({
            'align': 'center',
            'valign': 'vcenter',
            'border': 1
        })
        
        currency_format = self.workbook.add_format({
            'num_format': '$#,##0.00',
            'align': 'center',
            'border': 1
        })
        
        # Generate all dashboard sheets
        self._create_overview_sheet(title_format, header_format, data_format, currency_format)
        self._create_low_stock_sheet(title_format, header_format, data_format, currency_format)
        self._create_category_analysis_sheet(title_format, header_format, data_format, currency_format)
        self._create_supplier_performance_sheet(title_format, header_format, data_format, currency_format)
        self._create_transaction_trends_sheet(title_format, header_format, data_format, currency_format)
        self._create_charts_sheet(title_format)
        
        self.workbook.close()
        buffer.seek(0)
        
        return buffer
    
    def _create_overview_sheet(self, title_format, header_format, data_format, currency_format):
        """Dashboard Overview with key metrics"""
        worksheet = self.workbook.add_worksheet('Dashboard Overview')
        
        # Title
        worksheet.merge_range('A1:F1', 'Inventory Management Dashboard', title_format)
        worksheet.set_row(0, 30)
        
        # Current date
        worksheet.write('A3', f'Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M")}', data_format)
        
        # Get summary data
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    COUNT(DISTINCT p.product_id) as total_products,
                    COUNT(DISTINCT s.supplier_id) as total_suppliers,
                    SUM(i.quantity_on_hand * p.unit_price) as total_inventory_value,
                    SUM(CASE WHEN i.quantity_on_hand <= i.minimum_stock_level THEN 1 ELSE 0 END) as low_stock_items,
                    SUM(CASE WHEN i.quantity_on_hand <= 0 THEN 1 ELSE 0 END) as out_of_stock_items,
                    AVG(i.quantity_on_hand) as avg_stock_level
                FROM products p
                JOIN inventory i ON p.product_id = i.product_id
                LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id;
            """)
            
            summary = cursor.fetchone()
        
        # Key metrics section
        worksheet.write('A5', 'KEY METRICS', header_format)
        worksheet.write('A6', 'Total Products:', data_format)
        worksheet.write('B6', summary[0] or 0, data_format)
        worksheet.write('A7', 'Total Suppliers:', data_format)
        worksheet.write('B7', summary[1] or 0, data_format)
        worksheet.write('A8', 'Total Inventory Value:', data_format)
        worksheet.write('B8', summary[2] or 0, currency_format)
        worksheet.write('A9', 'Low Stock Items:', data_format)
        worksheet.write('B9', summary[3] or 0, data_format)
        worksheet.write('A10', 'Out of Stock Items:', data_format)
        worksheet.write('B10', summary[4] or 0, data_format)
        worksheet.write('A11', 'Average Stock Level:', data_format)
        worksheet.write('B11', round(summary[5] or 0, 2), data_format)
        
        # Recent transactions
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    p.name,
                    t.transaction_type,
                    t.quantity,
                    t.transaction_date
                FROM transactions t
                JOIN products p ON t.product_id = p.product_id
                ORDER BY t.transaction_date DESC
                LIMIT 10;
            """)
            
            recent_transactions = cursor.fetchall()
        
        # Recent transactions table
        worksheet.write('D5', 'RECENT TRANSACTIONS', header_format)
        headers = ['Product', 'Type', 'Quantity', 'Date']
        for col, header in enumerate(headers):
            worksheet.write(5, col + 4, header, header_format)
        
        for row, transaction in enumerate(recent_transactions, start=6):
            for col, value in enumerate(transaction):
                if col == 3:  # Date column
                    worksheet.write_datetime(row, col + 4, value, data_format)
                else:
                    worksheet.write(row, col + 4, value, data_format)
        
        # Set column widths
        worksheet.set_column('A:A', 20)
        worksheet.set_column('B:B', 15)
        worksheet.set_column('D:G', 15)
    
    def _create_low_stock_sheet(self, title_format, header_format, data_format, currency_format):
        """Low Stock Alerts sheet"""
        worksheet = self.workbook.add_worksheet('Low Stock Alerts')
        
        worksheet.merge_range('A1:I1', 'Low Stock Alert Report', title_format)
        worksheet.set_row(0, 30)
        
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
            
            low_stock_data = cursor.fetchall()
        
        # Headers
        headers = ['Product Name', 'SKU', 'Category', 'Current Stock', 'Min Level', 
                  'Shortage', 'Supplier', 'Unit Price', 'Reorder Cost']
        
        for col, header in enumerate(headers):
            worksheet.write(2, col, header, header_format)
        
        # Data
        total_reorder_cost = 0
        for row, item in enumerate(low_stock_data, start=3):
            for col, value in enumerate(item):
                if col in [7, 8]:  # Price columns
                    worksheet.write(row, col, value or 0, currency_format)
                else:
                    worksheet.write(row, col, value or '', data_format)
            
            if item[8]:
                total_reorder_cost += item[8]
        
        # Total row
        if low_stock_data:
            total_row = len(low_stock_data) + 4
            worksheet.write(total_row, 7, 'TOTAL REORDER COST:', header_format)
            worksheet.write(total_row, 8, total_reorder_cost, currency_format)
        
        # Set column widths
        worksheet.set_column('A:A', 25)
        worksheet.set_column('B:C', 15)
        worksheet.set_column('D:F', 12)
        worksheet.set_column('G:G', 20)
        worksheet.set_column('H:I', 15)
    
    def _create_category_analysis_sheet(self, title_format, header_format, data_format, currency_format):
        """Category-wise analysis"""
        worksheet = self.workbook.add_worksheet('Category Analysis')
        
        worksheet.merge_range('A1:G1', 'Category-wise Inventory Analysis', title_format)
        worksheet.set_row(0, 30)
        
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
                ORDER BY total_inventory_value DESC;
            """)
            
            category_data = cursor.fetchall()
        
        headers = ['Category', 'Total Products', 'Low Stock Items', 'Out of Stock Items', 
                  'Avg Stock Level', 'Total Value']
        
        for col, header in enumerate(headers):
            worksheet.write(2, col, header, header_format)
        
        for row, item in enumerate(category_data, start=3):
            for col, value in enumerate(item):
                if col == 5:  # Total value column
                    worksheet.write(row, col, value or 0, currency_format)
                else:
                    worksheet.write(row, col, value or 0, data_format)
        
        worksheet.set_column('A:A', 20)
        worksheet.set_column('B:E', 15)
        worksheet.set_column('F:F', 18)
    
    def _create_supplier_performance_sheet(self, title_format, header_format, data_format, currency_format):
        """Supplier performance analysis"""
        worksheet = self.workbook.add_worksheet('Supplier Performance')
        
        worksheet.merge_range('A1:F1', 'Supplier Performance Analysis', title_format)
        worksheet.set_row(0, 30)
        
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    s.name as supplier_name,
                    COUNT(DISTINCT p.product_id) as products_supplied,
                    SUM(i.quantity_on_hand) as total_stock_on_hand,
                    SUM(i.quantity_on_hand * p.unit_price) as inventory_value,
                    SUM(CASE WHEN i.quantity_on_hand <= i.minimum_stock_level THEN 1 ELSE 0 END) as products_needing_reorder,
                    ROUND(AVG(CASE 
                        WHEN i.quantity_on_hand <= i.minimum_stock_level THEN 0 
                        ELSE 1 
                    END) * 100, 2) as stock_adequacy_percentage
                FROM suppliers s
                LEFT JOIN products p ON s.supplier_id = p.supplier_id
                LEFT JOIN inventory i ON p.product_id = i.product_id
                GROUP BY s.supplier_id, s.name
                HAVING products_supplied > 0
                ORDER BY inventory_value DESC;
            """)
            
            supplier_data = cursor.fetchall()
        
        headers = ['Supplier Name', 'Products Supplied', 'Total Stock', 'Inventory Value', 
                  'Items Needing Reorder', 'Stock Adequacy %']
        
        for col, header in enumerate(headers):
            worksheet.write(2, col, header, header_format)
        
        for row, item in enumerate(supplier_data, start=3):
            for col, value in enumerate(item):
                if col == 3:  # Inventory value
                    worksheet.write(row, col, value or 0, currency_format)
                else:
                    worksheet.write(row, col, value or 0, data_format)
        
        worksheet.set_column('A:A', 25)
        worksheet.set_column('B:F', 15)
    
    def _create_transaction_trends_sheet(self, title_format, header_format, data_format, currency_format):
        """Transaction trends analysis"""
        worksheet = self.workbook.add_worksheet('Transaction Trends')
        
        worksheet.merge_range('A1:E1', 'Transaction Trends - Last 12 Months', title_format)
        worksheet.set_row(0, 30)
        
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
            
            trend_data = cursor.fetchall()
        
        headers = ['Month', 'Transaction Type', 'Count', 'Total Quantity', 'Total Value']
        
        for col, header in enumerate(headers):
            worksheet.write(2, col, header, header_format)
        
        for row, item in enumerate(trend_data, start=3):
            for col, value in enumerate(item):
                if col == 4:  # Total value
                    worksheet.write(row, col, value or 0, currency_format)
                else:
                    worksheet.write(row, col, value or '', data_format)
        
        worksheet.set_column('A:E', 15)
    
    def _create_charts_sheet(self, title_format):
        """Create a sheet with charts and visualizations"""
        worksheet = self.workbook.add_worksheet('Charts & Visualizations')
        
        worksheet.merge_range('A1:H1', 'Inventory Dashboard Charts', title_format)
        worksheet.set_row(0, 30)
        
        # Get data for charts
        with connection.cursor() as cursor:
            # Category distribution
            cursor.execute("""
                SELECT 
                    p.category,
                    COUNT(*) as product_count,
                    SUM(i.quantity_on_hand * p.unit_price) as category_value
                FROM products p
                JOIN inventory i ON p.product_id = i.product_id
                GROUP BY p.category
                ORDER BY category_value DESC;
            """)
            
            category_data = cursor.fetchall()
        
        # Create category distribution chart
        if category_data:
            chart = self.workbook.add_chart({'type': 'pie'})
            
            # Write chart data
            worksheet.write('A5', 'Category Distribution by Value', header_format)
            worksheet.write('A6', 'Category')
            worksheet.write('B6', 'Value')
            
            for row, (category, count, value) in enumerate(category_data, start=7):
                worksheet.write(row, 0, category)
                worksheet.write(row, 1, value or 0)
            
            chart.add_series({
                'categories': f'=\'Charts & Visualizations\'!$A$7:$A${6 + len(category_data)}',
                'values': f'=\'Charts & Visualizations\'!$B$7:$B${6 + len(category_data)}',
                'data_labels': {'percentage': True},
            })
            
            chart.set_title({'name': 'Inventory Value by Category'})
            chart.set_size({'width': 480, 'height': 288})
            worksheet.insert_chart('D5', chart)
        
        # Create stock status chart
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    'Normal Stock' as status,
                    COUNT(*) as count
                FROM inventory i
                WHERE i.quantity_on_hand > i.minimum_stock_level
                UNION ALL
                SELECT 
                    'Low Stock' as status,
                    COUNT(*) as count
                FROM inventory i
                WHERE i.quantity_on_hand <= i.minimum_stock_level AND i.quantity_on_hand > 0
                UNION ALL
                SELECT 
                    'Out of Stock' as status,
                    COUNT(*) as count
                FROM inventory i
                WHERE i.quantity_on_hand <= 0;
            """)
            
            status_data = cursor.fetchall()
        
        if status_data:
            chart2 = self.workbook.add_chart({'type': 'column'})
            
            worksheet.write('A20', 'Stock Status Distribution', header_format)
            worksheet.write('A21', 'Status')
            worksheet.write('B21', 'Count')
            
            for row, (status, count) in enumerate(status_data, start=22):
                worksheet.write(row, 0, status)
                worksheet.write(row, 1, count or 0)
            
            chart2.add_series({
                'categories': f'=\'Charts & Visualizations\'!$A$22:$A${21 + len(status_data)}',
                'values': f'=\'Charts & Visualizations\'!$B$22:$B${21 + len(status_data)}',
                'fill': {'color': '#4472C4'},
            })
            
            chart2.set_title({'name': 'Stock Status Distribution'})
            chart2.set_size({'width': 480, 'height': 288})
            worksheet.insert_chart('D20', chart2)

def generate_excel_dashboard():
    """Generate and return Excel dashboard"""
    generator = ExcelDashboardGenerator()
    buffer = generator.generate_complete_dashboard()
    
    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="inventory_dashboard_{datetime.now().strftime("%Y%m%d_%H%M")}.xlsx"'
    
    return response