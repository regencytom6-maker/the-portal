# simple_check_bmrs.py
import os
import django
import sys

print("Script starting...")
sys.stdout.flush()

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

from bmr.models import BMR
from raw_materials.models import MaterialDispensing, MaterialDispensingItem, RawMaterialBatch

def check_bmr(bmr_number):
    """Check dispensing status for a specific BMR"""
    print(f"Checking BMR {bmr_number}")
    sys.stdout.flush()
    
    # Find the BMR
    bmr = BMR.objects.filter(bmr_number=bmr_number).first()
    if not bmr:
        print(f"  BMR {bmr_number} not found")
        return
        
    print(f"  Found BMR {bmr.bmr_number} (Batch: {bmr.batch_number})")
    
    # Check for dispensing records
    dispensings = MaterialDispensing.objects.filter(bmr=bmr)
    print(f"  Found {dispensings.count()} dispensing records")
    
    for dispensing in dispensings:
        print(f"  Dispensing ID: {dispensing.id}, Reference: {dispensing.dispensing_reference}")
        
        # Check for dispensing items
        items = MaterialDispensingItem.objects.filter(dispensing=dispensing)
        print(f"    Found {items.count()} dispensing items")
        
        for item in items:
            batch = item.material_batch
            print(f"    Item ID: {item.id}, Material: {batch.material.material_name}")
            print(f"      Batch: {batch.batch_number}, Remaining: {batch.quantity_remaining}")

def main():
    # BMRs to check
    bmrs_to_check = ['BMR20250010', 'BMR20250011', 'BMR20250012']
    
    print(f"Checking {len(bmrs_to_check)} BMRs")
    sys.stdout.flush()
    
    # Check each BMR
    for bmr_number in bmrs_to_check:
        print('-' * 50)
        check_bmr(bmr_number)
        print('-' * 50)
    
    print("Script completed")
    sys.stdout.flush()

if __name__ == "__main__":
    main()
print(f"Total dispensing records: {MaterialDispensing.objects.count()}")
print(f"Total dispensing items: {MaterialDispensingItem.objects.count()}")
print(f"Dispensed items: {MaterialDispensingItem.objects.filter(is_dispensed=True).count()}")
