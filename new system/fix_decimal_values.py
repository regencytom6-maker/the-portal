"""
Fix invalid decimal values in the database.
Run this script directly with: py fix_decimal_values.py
"""

import os
import sys
import django

# Set up Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

from raw_materials.models import RawMaterialBatch
from raw_materials.utils import safe_decimal_conversion
from decimal import Decimal, InvalidOperation
import logging

def fix_decimal_values(dry_run=False, max_value=9999.9999):
    """
    Fix invalid decimal values in RawMaterialBatch model
    
    Args:
        dry_run: If True, only show what would be changed without making changes
        max_value: Maximum allowed value for decimal fields
    """
    print(f"Starting cleanup of RawMaterialBatch records...")
    print(f"Maximum allowed value: {max_value}")
    if dry_run:
        print("DRY RUN MODE - No changes will be made")
    
    fixed_records = 0
    total_records = RawMaterialBatch.objects.count()
    print(f"Total records to check: {total_records}")
    
    # Process all RawMaterialBatch records
    for batch in RawMaterialBatch.objects.all():
        changed = False
        original_received = batch.quantity_received
        original_remaining = batch.quantity_remaining
        
        # Fix quantity_received
        try:
            batch.quantity_received = safe_decimal_conversion(
                batch.quantity_received, 
                default='0.0',
                max_value=max_value
            )
            if batch.quantity_received != original_received:
                print(f"  Fixing quantity_received for batch {batch.batch_number}: {original_received} → {batch.quantity_received}")
                changed = True
        except Exception as e:
            print(f"  Error fixing quantity_received for batch {batch.batch_number}: {e}")
            batch.quantity_received = Decimal('0.0')
            changed = True
        
        # Fix quantity_remaining
        try:
            batch.quantity_remaining = safe_decimal_conversion(
                batch.quantity_remaining, 
                default='0.0',
                max_value=max_value
            )
            if batch.quantity_remaining != original_remaining:
                print(f"  Fixing quantity_remaining for batch {batch.batch_number}: {original_remaining} → {batch.quantity_remaining}")
                changed = True
        except Exception as e:
            print(f"  Error fixing quantity_remaining for batch {batch.batch_number}: {e}")
            batch.quantity_remaining = Decimal('0.0')
            changed = True
        
        # Ensure quantity_remaining <= quantity_received
        if batch.quantity_remaining > batch.quantity_received:
            print(f"  Adjusting quantity_remaining to match quantity_received for batch {batch.batch_number}")
            batch.quantity_remaining = batch.quantity_received
            changed = True
        
        # Save changes if needed
        if changed:
            fixed_records += 1
            if not dry_run:
                try:
                    batch.save()
                    print(f"  ✓ Fixed batch {batch.batch_number}")
                except Exception as e:
                    print(f"  ✗ Error saving batch {batch.batch_number}: {e}")
    
    # Summary
    if fixed_records > 0:
        if dry_run:
            print(f"\nFound {fixed_records} records that would be fixed (dry run)")
            print("Run again with --apply to apply changes")
        else:
            print(f"\nSuccessfully fixed {fixed_records} records")
    else:
        print("\nNo invalid records found. Database is clean!")
    
    return fixed_records

if __name__ == "__main__":
    # Parse command line arguments
    import argparse
    parser = argparse.ArgumentParser(description='Fix invalid decimal values in RawMaterialBatch model')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be fixed without making changes')
    parser.add_argument('--max-value', type=float, default=9999.9999, help='Maximum allowed value for decimal fields')
    parser.add_argument('--apply', action='store_true', help='Apply changes (not a dry run)')
    
    args = parser.parse_args()
    
    # If --apply is specified, override --dry-run
    if args.apply:
        args.dry_run = False
    
    # Run the fix
    fix_decimal_values(dry_run=args.dry_run, max_value=args.max_value)