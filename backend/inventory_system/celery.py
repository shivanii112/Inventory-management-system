import os
from celery import Celery

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'inventory_system.settings')

app = Celery('inventory_system')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Periodic task schedule
from celery.schedules import crontab

app.conf.beat_schedule = {
    'check-low-stock-every-hour': {
        'task': 'inventory.tasks.check_low_stock',
        'schedule': crontab(minute=0),  # Run every hour
    },
    'daily-report': {
        'task': 'inventory.tasks.generate_daily_report',
        'schedule': crontab(hour=9, minute=0),  # Run daily at 9 AM
    },
}

app.conf.timezone = 'UTC'

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')