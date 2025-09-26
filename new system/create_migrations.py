"""
Create migrations for the SystemNotification model
"""
import os
import sys
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

# Make migrations
from django.core.management import call_command
print("Creating migrations for workflow app...")
call_command('makemigrations', 'workflow')
print("Done. Now apply the migrations...")
call_command('migrate', 'workflow')
print("Migrations completed successfully.")

print("\nSystemNotification model is now ready to use.")
print("Restart your Django server to ensure all changes take effect.")