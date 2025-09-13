from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.db import connection
import logging

logger = logging.getLogger(__name__)

@shared_task
def check_low_stock():
    """
    Automated task to check for low stock items and send alerts
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    p.name as product_name,
                    p.sku,
                    p.category,
                    i.quantity_on_hand,
                    i.minimum_stock_level,
                    (i.minimum_stock_level - i.quantity_on_hand) as shortage_quantity,
                    COALESCE(s.name, 'No Supplier') as supplier_name,
                    COALESCE(s.email, '') as supplier_email,
                    p.unit_price,
                    (i.minimum_stock_level - i.quantity_on_hand) * p.unit_price as reorder_cost
                FROM products p
                JOIN inventory i ON p.product_id = i.product_id
                LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
                WHERE i.quantity_on_hand <= i.minimum_stock_level
                ORDER BY (i.minimum_stock_level - i.quantity_on_hand) DESC;
            """)
            
            columns = [col[0] for col in cursor.description]
            low_stock_items = []
            for row in cursor.fetchall():
                low_stock_items.append(dict(zip(columns, row)))
        
        if low_stock_items:
            # Send email alert
            subject = f"Low Stock Alert - {len(low_stock_items)} items need attention"
            
            # Create email content
            message_lines = [
                "Low Stock Alert Report",
                "=" * 50,
                f"Found {len(low_stock_items)} items that need restocking:",
                ""
            ]
            
            total_reorder_cost = 0
            for item in low_stock_items:
                message_lines.append(
                    f"• {item['product_name']} ({item['sku']})"
                )
                message_lines.append(
                    f"  Current Stock: {item['quantity_on_hand']} | "
                    f"Min Level: {item['minimum_stock_level']} | "
                    f"Shortage: {item['shortage_quantity']}"
                )
                message_lines.append(
                    f"  Category: {item['category']} | "
                    f"Supplier: {item['supplier_name']}"
                )
                message_lines.append(
                    f"  Estimated Reorder Cost: ${item['reorder_cost']:.2f}"
                )
                message_lines.append("")
                total_reorder_cost += float(item['reorder_cost'] or 0)
            
            message_lines.append(f"Total Estimated Reorder Cost: ${total_reorder_cost:.2f}")
            message_lines.append("")
            message_lines.append("Please take immediate action to restock these items.")
            
            message = "\n".join(message_lines)
            
            # Send email to configured recipients
            if settings.ALERT_EMAIL_RECIPIENTS:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=settings.ALERT_EMAIL_RECIPIENTS,
                    fail_silently=False,
                )
                logger.info(f"Low stock alert sent to {len(settings.ALERT_EMAIL_RECIPIENTS)} recipients")
            
            return {
                'status': 'success',
                'low_stock_items': len(low_stock_items),
                'total_reorder_cost': total_reorder_cost,
                'email_sent': len(settings.ALERT_EMAIL_RECIPIENTS) > 0
            }
        else:
            logger.info("No low stock items found")
            return {
                'status': 'success',
                'low_stock_items': 0,
                'message': 'No low stock items found'
            }
    
    except Exception as e:
        logger.error(f"Error in check_low_stock task: {str(e)}")
        return {
            'status': 'error',
            'message': str(e)
        }

@shared_task
def generate_daily_report():
    """
    Generate daily inventory report
    """
    try:
        with connection.cursor() as cursor:
            # Get summary statistics
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_products,
                    SUM(i.quantity_on_hand * p.unit_price) as total_inventory_value,
                    SUM(CASE WHEN i.quantity_on_hand <= i.minimum_stock_level THEN 1 ELSE 0 END) as low_stock_items,
                    SUM(CASE WHEN i.quantity_on_hand <= 0 THEN 1 ELSE 0 END) as out_of_stock_items
                FROM products p
                JOIN inventory i ON p.product_id = i.product_id;
            """)
            
            stats = cursor.fetchone()
            
            # Get today's transactions
            cursor.execute("""
                SELECT 
                    transaction_type,
                    COUNT(*) as count,
                    SUM(quantity) as total_quantity
                FROM transactions 
                WHERE DATE(transaction_date) = CURDATE()
                GROUP BY transaction_type;
            """)
            
            transactions = cursor.fetchall()
            
            subject = "Daily Inventory Report"
            message_lines = [
                "Daily Inventory Report",
                "=" * 30,
                "",
                "Inventory Summary:",
                f"• Total Products: {stats[0]}",
                f"• Total Inventory Value: ${stats[1]:.2f}" if stats[1] else "• Total Inventory Value: $0.00",
                f"• Low Stock Items: {stats[2]}",
                f"• Out of Stock Items: {stats[3]}",
                "",
                "Today's Transaction Activity:"
            ]
            
            if transactions:
                for trans_type, count, total_qty in transactions:
                    message_lines.append(f"• {trans_type}: {count} transactions, {total_qty} items")
            else:
                message_lines.append("• No transactions recorded today")
            
            message = "\n".join(message_lines)
            
            if settings.ALERT_EMAIL_RECIPIENTS:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=settings.ALERT_EMAIL_RECIPIENTS,
                    fail_silently=False,
                )
            
            return {'status': 'success', 'report_sent': True}
    
    except Exception as e:
        logger.error(f"Error in generate_daily_report task: {str(e)}")
        return {'status': 'error', 'message': str(e)}

@shared_task
def update_stock_from_transaction(transaction_id):
    """
    Update stock levels when a transaction is processed
    """
    try:
        from .models import Transaction, Inventory
        
        transaction = Transaction.objects.select_related('product').get(
            transaction_id=transaction_id
        )
        inventory = Inventory.objects.get(product=transaction.product)
        
        # Update inventory based on transaction type
        if transaction.transaction_type == 'IN':
            inventory.quantity_on_hand += transaction.quantity
        elif transaction.transaction_type == 'OUT':
            inventory.quantity_on_hand -= transaction.quantity
        elif transaction.transaction_type == 'ADJUSTMENT':
            inventory.quantity_on_hand += transaction.quantity
        
        inventory.save()
        
        # Check if this update caused low stock condition
        if inventory.is_low_stock:
            # Trigger immediate low stock alert for this item
            subject = f"URGENT: Low Stock Alert - {inventory.product.name}"
            message = f"""
            URGENT LOW STOCK ALERT
            
            Product: {inventory.product.name} ({inventory.product.sku})
            Current Stock: {inventory.quantity_on_hand}
            Minimum Level: {inventory.minimum_stock_level}
            Category: {inventory.product.category}
            
            This item has reached or fallen below the minimum stock level.
            Immediate action required for restocking.
            """
            
            if settings.ALERT_EMAIL_RECIPIENTS:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=settings.ALERT_EMAIL_RECIPIENTS,
                    fail_silently=False,
                )
        
        return {
            'status': 'success',
            'updated_stock': inventory.quantity_on_hand,
            'stock_status': inventory.stock_status,
            'alert_sent': inventory.is_low_stock
        }
    
    except Exception as e:
        logger.error(f"Error in update_stock_from_transaction task: {str(e)}")
        return {'status': 'error', 'message': str(e)}