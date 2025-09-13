// API Base URL - adjust this based on your Django server
const API_BASE_URL = 'http://localhost:8000/api';

// Global variables
let dashboardData = {};
let charts = {};

// Initialize the dashboard
document.addEventListener('DOMContentLoaded', function() {
    loadDashboardData();
    loadProducts();
});

// Load all dashboard data
async function loadDashboardData() {
    try {
        await Promise.all([
            loadDashboardStats(),
            loadLowStockAlerts(),
            loadRecentTransactions(),
            loadCategoryStats()
        ]);
        createCharts();
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        showError('Failed to load dashboard data');
    }
}

// Load dashboard statistics
async function loadDashboardStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/dashboard/stats/`);
        const data = await response.json();
        
        document.getElementById('total-products').textContent = data.total_products || 0;
        document.getElementById('inventory-value').textContent = 
            `$${(data.total_inventory_value || 0).toLocaleString()}`;
        document.getElementById('low-stock-items').textContent = data.low_stock_items || 0;
        document.getElementById('out-of-stock-items').textContent = data.out_of_stock_items || 0;
        
        dashboardData.stats = data;
    } catch (error) {
        console.error('Error loading dashboard stats:', error);
    }
}

// Load low stock alerts
async function loadLowStockAlerts() {
    try {
        const response = await fetch(`${API_BASE_URL}/alerts/low-stock/`);
        const data = await response.json();
        
        const tbody = document.querySelector('#low-stock-table tbody');
        
        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="loading">No low stock alerts - all items are well stocked!</td></tr>';
            return;
        }
        
        tbody.innerHTML = data.map(item => `
            <tr>
                <td>${item.product_name}</td>
                <td>${item.sku}</td>
                <td>${item.category}</td>
                <td>${item.quantity_on_hand}</td>
                <td>${item.minimum_stock_level}</td>
                <td><strong>${item.shortage_quantity}</strong></td>
                <td>${item.supplier_name || 'No Supplier'}</td>
                <td>$${(item.reorder_cost || 0).toFixed(2)}</td>
            </tr>
        `).join('');
        
        dashboardData.lowStock = data;
    } catch (error) {
        console.error('Error loading low stock alerts:', error);
        document.querySelector('#low-stock-table tbody').innerHTML = 
            '<tr><td colspan="8" class="loading">Failed to load low stock alerts</td></tr>';
    }
}

// Load recent transactions
async function loadRecentTransactions() {
    try {
        const response = await fetch(`${API_BASE_URL}/transactions/?ordering=-transaction_date`);
        const data = await response.json();
        
        const tbody = document.querySelector('#transactions-table tbody');
        
        if (!data.results || data.results.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="loading">No recent transactions found</td></tr>';
            return;
        }
        
        tbody.innerHTML = data.results.slice(0, 20).map(transaction => {
            const date = new Date(transaction.transaction_date).toLocaleDateString();
            const transactionClass = transaction.transaction_type.toLowerCase();
            
            return `
                <tr>
                    <td>${date}</td>
                    <td>${transaction.product_name}</td>
                    <td><span class="transaction-type ${transactionClass}">${transaction.transaction_type}</span></td>
                    <td>${transaction.quantity}</td>
                    <td>$${(transaction.unit_price || 0).toFixed(2)}</td>
                    <td>$${(transaction.total_value || 0).toFixed(2)}</td>
                    <td>${transaction.user_id}</td>
                </tr>
            `;
        }).join('');
        
        dashboardData.transactions = data.results;
    } catch (error) {
        console.error('Error loading recent transactions:', error);
        document.querySelector('#transactions-table tbody').innerHTML = 
            '<tr><td colspan="7" class="loading">Failed to load transactions</td></tr>';
    }
}

// Load category statistics for charts
async function loadCategoryStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/analytics/category-stats/`);
        const data = await response.json();
        dashboardData.categories = data;
    } catch (error) {
        console.error('Error loading category stats:', error);
        dashboardData.categories = [];
    }
}

// Load products for transaction form
async function loadProducts() {
    try {
        const response = await fetch(`${API_BASE_URL}/products/`);
        const data = await response.json();
        
        const select = document.getElementById('product-select');
        select.innerHTML = '<option value="">Select a product...</option>';
        
        if (data.results) {
            data.results.forEach(product => {
                const option = document.createElement('option');
                option.value = product.product_id;
                option.textContent = `${product.name} (${product.sku})`;
                select.appendChild(option);
            });
        }
    } catch (error) {
        console.error('Error loading products:', error);
    }
}

// Create charts
function createCharts() {
    createCategoryChart();
    createStockStatusChart();
}

// Create category distribution chart
function createCategoryChart() {
    const ctx = document.getElementById('categoryChart').getContext('2d');
    
    if (charts.categoryChart) {
        charts.categoryChart.destroy();
    }
    
    const categories = dashboardData.categories || [];
    
    charts.categoryChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: categories.map(cat => cat.category),
            datasets: [{
                data: categories.map(cat => cat.total_inventory_value || 0),
                backgroundColor: [
                    '#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6',
                    '#1abc9c', '#34495e', '#e67e22', '#95a5a6', '#f1c40f'
                ],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        usePointStyle: true
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `${context.label}: $${context.raw.toLocaleString()}`;
                        }
                    }
                }
            }
        }
    });
}

// Create stock status distribution chart
function createStockStatusChart() {
    const ctx = document.getElementById('stockStatusChart').getContext('2d');
    
    if (charts.stockStatusChart) {
        charts.stockStatusChart.destroy();
    }
    
    const stats = dashboardData.stats || {};
    const normalStock = (stats.total_products || 0) - (stats.low_stock_items || 0) - (stats.out_of_stock_items || 0);
    
    charts.stockStatusChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Normal Stock', 'Low Stock', 'Out of Stock'],
            datasets: [{
                data: [normalStock, stats.low_stock_items || 0, stats.out_of_stock_items || 0],
                backgroundColor: ['#2ecc71', '#f39c12', '#e74c3c'],
                borderColor: ['#27ae60', '#e67e22', '#c0392b'],
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 1
                    }
                }
            }
        }
    });
}

// Export functions
async function exportExcel() {
    try {
        showLoading('Generating Excel report...');
        const response = await fetch(`${API_BASE_URL}/export/excel/dashboard/`);
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `inventory_dashboard_${new Date().toISOString().split('T')[0]}.xlsx`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            showSuccess('Excel report downloaded successfully!');
        } else {
            throw new Error('Failed to generate Excel report');
        }
    } catch (error) {
        console.error('Error exporting Excel:', error);
        showError('Failed to export Excel report');
    } finally {
        hideLoading();
    }
}

async function exportLowStock() {
    try {
        const response = await fetch(`${API_BASE_URL}/export/csv/low-stock/`);
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `low_stock_report_${new Date().toISOString().split('T')[0]}.csv`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            showSuccess('Low stock report downloaded successfully!');
        } else {
            throw new Error('Failed to generate CSV report');
        }
    } catch (error) {
        console.error('Error exporting low stock CSV:', error);
        showError('Failed to export low stock report');
    }
}

async function exportTransactions() {
    try {
        const response = await fetch(`${API_BASE_URL}/export/csv/transactions/`);
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `transactions_report_${new Date().toISOString().split('T')[0]}.csv`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            showSuccess('Transactions report downloaded successfully!');
        } else {
            throw new Error('Failed to generate CSV report');
        }
    } catch (error) {
        console.error('Error exporting transactions CSV:', error);
        showError('Failed to export transactions report');
    }
}

// Modal functions
function showAddTransactionModal() {
    document.getElementById('add-transaction-modal').style.display = 'block';
}

function closeModal() {
    document.getElementById('add-transaction-modal').style.display = 'none';
    document.getElementById('transaction-form').reset();
}

// Transaction form handling
document.getElementById('transaction-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = {
        product_id: document.getElementById('product-select').value,
        transaction_type: document.getElementById('transaction-type').value,
        quantity: parseInt(document.getElementById('quantity').value),
        unit_price: parseFloat(document.getElementById('unit-price').value) || null,
        notes: document.getElementById('notes').value,
        reference_number: document.getElementById('reference-number').value,
        user_id: 'web_user'
    };
    
    try {
        showLoading('Processing transaction...');
        const response = await fetch(`${API_BASE_URL}/transactions/process/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        if (response.ok) {
            const result = await response.json();
            showSuccess('Transaction processed successfully!');
            closeModal();
            refreshData();
        } else {
            const error = await response.json();
            throw new Error(error.error || 'Failed to process transaction');
        }
    } catch (error) {
        console.error('Error processing transaction:', error);
        showError('Failed to process transaction: ' + error.message);
    } finally {
        hideLoading();
    }
});

// Utility functions
function refreshData() {
    showLoading('Refreshing data...');
    loadDashboardData().then(() => {
        hideLoading();
        showSuccess('Data refreshed successfully!');
    }).catch(() => {
        hideLoading();
        showError('Failed to refresh data');
    });
}

function showLoading(message = 'Loading...') {
    // Simple loading implementation - you can enhance this
    console.log('Loading:', message);
}

function hideLoading() {
    console.log('Loading complete');
}

function showSuccess(message) {
    // Simple success notification - you can enhance this with a proper toast/notification system
    alert('✅ ' + message);
}

function showError(message) {
    // Simple error notification - you can enhance this with a proper toast/notification system
    alert('❌ ' + message);
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('add-transaction-modal');
    if (event.target === modal) {
        closeModal();
    }
}