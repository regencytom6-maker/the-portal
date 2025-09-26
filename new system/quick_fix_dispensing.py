# quick_fix_dispensing.py
import os
import django
import sys
from decimal import Decimal

print("Script starting...")
sys.stdout.flush()

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

from bmr.models import BMR, BMRMaterial
from raw_materials.models import MaterialDispensing, MaterialDispensingItem, RawMaterialBatch, RawMaterial
from products.models import ProductMaterial
from django.db import transaction

def fix_bmr(bmr_number):
    """Fix dispensing records for a specific BMR"""
    print(f"Fixing BMR {bmr_number}")
    sys.stdout.flush()
    
    # Find the BMR
    bmr = BMR.objects.filter(bmr_number=bmr_number).first()
    if not bmr:
        print(f"  BMR {bmr_number} not found")
        return
        
    print(f"  Found BMR {bmr.bmr_number} (Batch: {bmr.batch_number})")
    
    # Check for dispensing records
    dispensing = MaterialDispensing.objects.filter(bmr=bmr).first()
    if not dispensing:
        print(f"  No dispensing record found")
        return
        
    print(f"  Found dispensing record ID: {dispensing.id}, Reference: {dispensing.dispensing_reference}")
    
    # Check for dispensing items
    items = MaterialDispensingItem.objects.filter(dispensing=dispensing)
    if items.exists():
        print(f"  Found {items.count()} dispensing items - no fix needed")
        return
    
    print(f"  No dispensing items found - creating...")
    
    # Get product materials
    if not bmr.product:
        print(f"  BMR has no product associated")
        return
        
    product_materials = ProductMaterial.objects.filter(product=bmr.product)
    if not product_materials.exists():
        print(f"  No materials found for product {bmr.product.product_name}")
        return
        
    print(f"  Found {product_materials.count()} product materials")
    
    # Create BMRMaterial records if needed
    bmr_materials = list(BMRMaterial.objects.filter(bmr=bmr))
    if not bmr_materials:
        print(f"  No BMR materials found - creating from product materials")
        
        for pm in product_materials:
            try:
                material = pm.raw_material
                print(f"    Creating BMR material for {material.material_name}")
                
                bmr_material = BMRMaterial.objects.create(
                    bmr=bmr,
                    material_code=material.material_code,
                    material_name=material.material_name,
                    required_quantity=pm.required_quantity,
                    unit_of_measure=pm.unit_of_measure
                )
                bmr_materials.append(bmr_material)
                print(f"    Created BMR material ID: {bmr_material.id}")
            except Exception as e:
                print(f"    Error creating BMR material: {str(e)}")
    else:
        print(f"  Found {len(bmr_materials)} existing BMR materials")
    
    # Create dispensing items
    for bmr_material in bmr_materials:
        try:
            print(f"    Processing material {bmr_material.material_name}")
            
            # Find raw material
            raw_material = RawMaterial.objects.filter(material_code=bmr_material.material_code).first()
            if not raw_material:
                print(f"    No raw material found with code {bmr_material.material_code}")
                continue
                
            # Find batch
            batch = RawMaterialBatch.objects.filter(
                material=raw_material,
                status='approved',
                quantity_remaining__gt=0
            ).first()
            
            if not batch:
                print(f"    No available batch found for {raw_material.material_name}")
                continue
                
            # Create dispensing item
            try:
                required_qty = Decimal(str(bmr_material.required_quantity))
            except:
                required_qty = Decimal('10.0')  # Default
                
            print(f"    Creating dispensing item with batch {batch.batch_number}, quantity {required_qty}")
            
            # Check if enough quantity
            if batch.quantity_remaining < required_qty:
                print(f"    Not enough quantity - using remaining {batch.quantity_remaining}")
                required_qty = batch.quantity_remaining
                
            item = MaterialDispensingItem.objects.create(
                dispensing=dispensing,
                bmr_material=bmr_material,
                material_batch=batch,
                required_quantity=required_qty,
                dispensed_quantity=required_qty,
                is_dispensed=True  # Mark as already dispensed
            )
            
            # Update batch quantity directly
            batch.quantity_remaining -= required_qty
            batch.save()
            
            print(f"    Created dispensing item ID: {item.id} and updated batch quantity")
            
        except Exception as e:
            print(f"    Error processing material: {str(e)}")
    
    # Update BMR status to indicate materials dispensed
    bmr.material_status = 'dispensed'
    bmr.save()
    
    print(f"  Fixed BMR {bmr.bmr_number}")

def main():
    # BMRs to fix
    bmrs_to_fix = ['BMR20250010', 'BMR20250011', 'BMR20250012']
    
    print(f"Fixing {len(bmrs_to_fix)} BMRs")
    sys.stdout.flush()
    
    # Fix each BMR
    for bmr_number in bmrs_to_fix:
        print('-' * 50)
        fix_bmr(bmr_number)
        print('-' * 50)
    
    print("Script completed")
    sys.stdout.flush()

if __name__ == "__main__":
    main()
