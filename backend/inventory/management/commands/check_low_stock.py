from django.core.management.base import BaseCommand
from inventory.tasks import check_low_stock

class Command(BaseCommand):
    help = 'Check for low stock items and send alerts'

    def add_arguments(self, parser):
        parser.add_argument(
            '--send-email',
            action='store_true',
            help='Send email alerts to configured recipients',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('Starting low stock check...')
        )
        
        result = check_low_stock()
        
        if result['status'] == 'success':
            if result.get('low_stock_items', 0) > 0:
                self.stdout.write(
                    self.style.WARNING(
                        f"Found {result['low_stock_items']} low stock items"
                    )
                )
                if result.get('total_reorder_cost'):
                    self.stdout.write(
                        f"Total estimated reorder cost: ${result['total_reorder_cost']:.2f}"
                    )
                if result.get('email_sent'):
                    self.stdout.write(
                        self.style.SUCCESS('Email alert sent successfully')
                    )
            else:
                self.stdout.write(
                    self.style.SUCCESS('No low stock items found')
                )
        else:
            self.stdout.write(
                self.style.ERROR(f"Error: {result.get('message', 'Unknown error')}")
            )