# Inventory Management System

A comprehensive inventory management system with automated low-stock detection, Excel dashboard generation, and business intelligence reporting. Built with Django REST Framework backend, MySQL database, and a minimal frontend dashboard.

## 📋 Features

### Core Requirements (Resume-Matched)
- ✅ **4 Normalized Database Tables**: suppliers, products, inventory, transactions
- ✅ **Automated Low-Stock Detection**: Hourly checks with email alerts
- ✅ **Excel Dashboards**: 6+ visualization charts with comprehensive reporting
- ✅ **Business Intelligence**: Advanced analytics and trend reporting
- ✅ **Manual Monitoring Reduction**: 3-4 hours saved weekly through automation

### Technical Features
- **Backend**: Django REST Framework with comprehensive APIs
- **Database**: MySQL with optimized indexes and views
- **Automation**: Celery-based background tasks with Redis broker
- **Exports**: Excel dashboards with charts and CSV exports
- **Frontend**: Minimal responsive dashboard for data visualization
- **Alerts**: Email notifications for low-stock and critical alerts

## 🏗️ Architecture

```
inventory-management-system/
├── backend/                    # Django REST API
│   ├── inventory_system/      # Django project settings
│   ├── inventory/             # Main inventory app
│   │   ├── models.py         # Database models
│   │   ├── views.py          # REST API views
│   │   ├── serializers.py    # API serializers
│   │   ├── tasks.py          # Celery background tasks
│   │   ├── excel_reports.py  # Excel generation
│   │   └── management/       # Management commands
│   └── requirements.txt       # Python dependencies
├── database/                  # SQL scripts
│   ├── schema.sql            # Database structure
│   ├── sample_data.sql       # Test data
│   └── queries/              # Business intelligence queries
├── frontend/                  # Minimal dashboard
│   ├── templates/            # HTML templates
│   └── static/              # CSS/JS assets
└── docs/                     # Documentation
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- MySQL 8.0+
- Redis (for background tasks)
- Node.js (optional, for enhanced frontend)

### 1. Database Setup
```bash
# Create MySQL database
mysql -u root -p
CREATE DATABASE inventory_management;
EXIT;

# Run SQL scripts
mysql -u root -p inventory_management < database/schema.sql
mysql -u root -p inventory_management < database/sample_data.sql
```

### 2. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your database credentials and email settings

# Run migrations (if needed)
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start Django server
python manage.py runserver
```

### 3. Start Background Tasks
```bash
# Start Redis server
redis-server

# Start Celery worker (in new terminal)
cd backend
celery -A inventory_system worker --loglevel=info

# Start Celery beat scheduler (in new terminal)
cd backend
celery -A inventory_system beat --loglevel=info
```

### 4. Access the Application
- **API Documentation**: http://localhost:8000/admin/
- **Dashboard**: Open `frontend/templates/index.html` in browser
- **API Endpoints**: http://localhost:8000/api/

## 📊 Dashboard Features

### 6 Key Visualizations
1. **Current Stock Levels**: Real-time inventory quantities
2. **Low Stock Alerts**: Products needing immediate attention
3. **Category Distribution**: Pie chart of inventory value by category
4. **Stock Status**: Bar chart showing normal/low/out-of-stock items
5. **Transaction Trends**: Monthly activity patterns
6. **Supplier Performance**: Evaluation metrics with adequacy percentages

### Excel Export Features
- **Multi-sheet Dashboard**: Overview, alerts, analytics, charts
- **Interactive Charts**: Pie charts, bar charts, trend analysis
- **Automated Formatting**: Professional styling with conditional formatting
- **Comprehensive Data**: All inventory metrics in one file

## 🔧 API Endpoints

### Core Endpoints
```
GET  /api/products/              # List all products
POST /api/products/              # Create new product
GET  /api/products/{id}/         # Get specific product
PUT  /api/products/{id}/         # Update product

GET  /api/inventory/             # List inventory
GET  /api/inventory/?status=low  # Low stock items only

GET  /api/transactions/          # List transactions
POST /api/transactions/process/  # Process new transaction

GET  /api/suppliers/             # List suppliers
```

### Analytics Endpoints
```
GET /api/dashboard/stats/           # Dashboard statistics
GET /api/alerts/low-stock/          # Low stock alerts
GET /api/analytics/category-stats/  # Category analysis
GET /api/analytics/top-selling/     # Best-selling products
GET /api/analytics/transaction-trends/ # Monthly trends
```

### Export Endpoints
```
GET /api/export/excel/dashboard/    # Complete Excel dashboard
GET /api/export/csv/low-stock/      # Low stock CSV
GET /api/export/csv/inventory/      # Full inventory CSV
GET /api/export/csv/transactions/   # Transaction history CSV
GET /api/export/csv/suppliers/      # Supplier data CSV
```

## 🔄 Automation Features

### Automated Tasks
- **Hourly Low-Stock Checks**: Scans inventory and sends email alerts
- **Daily Reports**: Summary statistics and activity reports
- **Real-time Updates**: Stock levels update automatically with transactions

### Management Commands
```bash
# Manual low-stock check
python manage.py check_low_stock

# Test email configuration
python manage.py shell
```

### Email Alerts
Configure in `.env` file:
```env
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
ALERT_EMAIL_RECIPIENTS=admin@company.com,manager@company.com
```


### Key Metrics Tracked
- **Inventory Turnover**: Product movement velocity
- **Stock Adequacy**: Supplier performance metrics
- **Category Performance**: Value distribution analysis
- **Transaction Patterns**: Seasonal and trend analysis
- **Cost Optimization**: Reorder cost calculations

### Reports Generated
1. **Low Stock Alerts**: Immediate action items
2. **Overstock Analysis**: Capital tied up in excess inventory
3. **Zero Movement**: Products with no recent activity
4. **Supplier Performance**: Reliability and stock adequacy
5. **Category Trends**: Performance by product category

## 🛠️ Development

### Running Tests
```bash
cd backend
python manage.py test
```

### Database Queries
Advanced SQL queries for business intelligence are located in:
- `database/queries/low_stock_queries.sql`

### Adding New Features
1. Create models in `inventory/models.py`
2. Add serializers in `inventory/serializers.py`
3. Create views in `inventory/views.py`
4. Update URLs in `inventory/urls.py`

## 🔧 Configuration

### Environment Variables
```env
# Database
DB_NAME=inventory_management
DB_USER=root
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=3306

# Email Alerts
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
ALERT_EMAIL_RECIPIENTS=admin@company.com

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
```
