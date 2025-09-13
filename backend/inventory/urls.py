from django.urls import path
from . import views, export_views

urlpatterns = [
    # Supplier URLs
    path('suppliers/', views.SupplierListCreateView.as_view(), name='supplier-list'),
    path('suppliers/<int:supplier_id>/', views.SupplierDetailView.as_view(), name='supplier-detail'),
    
    # Product URLs
    path('products/', views.ProductListCreateView.as_view(), name='product-list'),
    path('products/<int:product_id>/', views.ProductDetailView.as_view(), name='product-detail'),
    
    # Inventory URLs
    path('inventory/', views.InventoryListCreateView.as_view(), name='inventory-list'),
    path('inventory/<int:inventory_id>/', views.InventoryDetailView.as_view(), name='inventory-detail'),
    
    # Transaction URLs
    path('transactions/', views.TransactionListCreateView.as_view(), name='transaction-list'),
    path('transactions/<int:transaction_id>/', views.TransactionDetailView.as_view(), name='transaction-detail'),
    path('transactions/process/', views.process_transaction, name='process-transaction'),
    
    # Reports and Analytics URLs
    path('alerts/low-stock/', views.low_stock_alerts, name='low-stock-alerts'),
    path('dashboard/stats/', views.dashboard_stats, name='dashboard-stats'),
    path('analytics/category-stats/', views.category_stats, name='category-stats'),
    path('analytics/top-selling/', views.top_selling_products, name='top-selling-products'),
    path('analytics/transaction-trends/', views.transaction_trends, name='transaction-trends'),
    
    # Export URLs
    path('export/excel/dashboard/', export_views.export_excel_dashboard, name='export-excel-dashboard'),
    path('export/csv/low-stock/', export_views.export_low_stock_csv, name='export-low-stock-csv'),
    path('export/csv/inventory/', export_views.export_inventory_csv, name='export-inventory-csv'),
    path('export/csv/transactions/', export_views.export_transactions_csv, name='export-transactions-csv'),
    path('export/csv/suppliers/', export_views.export_suppliers_csv, name='export-suppliers-csv'),
]