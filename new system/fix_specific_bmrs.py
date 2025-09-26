# fix_specific_bmrs.py
import os
import django
import sys
from decimal import Decimal
import logging
import traceback

# Setup logging
logging.basicConfig(
    filename='fix_bmrs.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Also log to console
console = logging.StreamHandler()
console.setLevel(logging.INFO)
logging.getLogger('').addHandler(console)

print("Script starting...")

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

from bmr.models import BMR, BMRMaterial
from raw_materials.models import MaterialDispensing, MaterialDispensingItem, RawMaterialBatch, RawMaterial
from raw_materials.dispensing_utils import update_material_quantities
from products.models import ProductMaterial
from django.db import transaction

def fix_bmr_dispensing(bmr_number):
    """Fix dispensing records for a specific BMR"""
    try:
        # Find the BMR
        bmr = BMR.objects.filter(bmr_number=bmr_number).first()
        if not bmr:
            logging.error(f"BMR {bmr_number} not found")
            return False
            
        logging.info(f"Processing BMR {bmr.bmr_number} (Batch: {bmr.batch_number})")
        
        # Check if there's a product
        if not bmr.product:
            logging.error(f"BMR {bmr_number} has no associated product")
            return False
            
        logging.info(f"Associated product: {bmr.product.product_name}")
        
        # Check for dispensing records
        dispensing = MaterialDispensing.objects.filter(bmr=bmr).first()
        if not dispensing:
            logging.error(f"No dispensing record found for BMR {bmr_number}")
            return False
            
        logging.info(f"Found dispensing record ID: {dispensing.id}, Reference: {dispensing.dispensing_reference}")
        
        # Check if there are dispensing items
        items = MaterialDispensingItem.objects.filter(dispensing=dispensing)
        if items.exists():
            logging.info(f"Dispensing already has {items.count()} items")
            
            # Check if any items need updating
            for item in items:
                if not item.is_dispensed:
                    logging.info(f"  Updating dispensing item {item.id}")
                    success = update_material_quantities(item)
                    if success:
                        logging.info(f"  Successfully updated quantities for item {item.id}")
                    else:
                        logging.error(f"  Failed to update quantities for item {item.id}")
            
            return True
        
        # No dispensing items found, create them from product materials
        logging.info(f"No dispensing items found, creating from product materials")
        
        # First check if BMR has materials
        bmr_materials = BMRMaterial.objects.filter(bmr=bmr)
        logging.info(f"BMR has {bmr_materials.count()} BMRMaterial records")
        
        if not bmr_materials.exists():
            logging.info(f"No BMRMaterial records found. Creating from product materials.")
            
            # Get product materials
            product_materials = ProductMaterial.objects.filter(product=bmr.product)
            if not product_materials.exists():
                logging.error(f"No materials found for product {bmr.product.product_name}")
                return False
                
            logging.info(f"Found {product_materials.count()} materials for product")
            
            # Create BMRMaterial records for each product material
            for pm in product_materials:
                try:
                    # Create BMRMaterial
                    logging.info(f"Creating BMRMaterial for {pm.raw_material.material_name}")
                    
                    bmr_material = BMRMaterial.objects.create(
                        bmr=bmr,
                        material_code=pm.raw_material.material_code,
                        material_name=pm.raw_material.material_name,
                        category=pm.raw_material.category,
                        required_quantity=pm.required_quantity,
                        unit_of_measure=pm.unit_of_measure,
                        is_active_ingredient=pm.is_active_ingredient
                    )
                    logging.info(f"  Created BMRMaterial: {bmr_material.material_name}")
                except Exception as e:
                    logging.error(f"  Error creating BMRMaterial: {str(e)}")
        
        # Refresh BMRMaterial list
        bmr_materials = BMRMaterial.objects.filter(bmr=bmr)
        logging.info(f"BMR has {bmr_materials.count()} material records")
        
        # Process each material
        for bmr_material in bmr_materials:
            try:
                # Find raw material by code
                raw_material = RawMaterial.objects.filter(material_code=bmr_material.material_code).first()
                
                if not raw_material:
                    logging.error(f"  No raw material found with code {bmr_material.material_code}")
                    continue
                
                # Find a batch for this material
                batch = RawMaterialBatch.objects.filter(
                    material=raw_material, 
                    status='approved',
                    quantity_remaining__gt=0
                ).first()
                
                if not batch:
                    logging.error(f"  No available batch found for {raw_material.material_name}")
                    continue
                
                # Calculate required quantity
                try:
                    required_qty = Decimal(str(bmr_material.required_quantity))
                except Exception:
                    logging.error(f"  Error converting quantity for {bmr_material.material_name}")
                    required_qty = Decimal('10.0')  # Default
                
                # Check if there's enough quantity
                if batch.quantity_remaining < required_qty:
                    available = batch.quantity_remaining
                    logging.warning(f"  Not enough quantity for {raw_material.material_name}. "
                                   f"Need {required_qty}, have {available}")
                    
                    # Use what's available
                    required_qty = available
                
                logging.info(f"  Creating dispensing item for {raw_material.material_name}, "
                            f"Quantity: {required_qty}, Batch: {batch.batch_number}")
                
                with transaction.atomic():
                    # Create the dispensing item
                    item = MaterialDispensingItem.objects.create(
                        dispensing=dispensing,
                        bmr_material=bmr_material,
                        material_batch=batch,
                        required_quantity=required_qty,
                        dispensed_quantity=required_qty,
                        is_dispensed=False  # Will be updated by update_material_quantities
                    )
                    
                    # Update the quantities
                    success = update_material_quantities(item)
                    if success:
                        logging.info(f"  Successfully created and processed item for {raw_material.material_name}")
                    else:
                        logging.error(f"  Failed to update quantities for {raw_material.material_name}")
            
            except Exception as e:
                logging.error(f"  Error processing BMR material {bmr_material.material_name}: {str(e)}")
                logging.error(traceback.format_exc())
        
        # Update BMR status
        bmr.material_status = 'dispensed'
        bmr.save()
        
        # Update dispensing status
        dispensing.status = 'completed'
        dispensing.save()
        
        return True
        
    except Exception as e:
        logging.error(f"Error fixing BMR {bmr_number}: {str(e)}")
        logging.error(traceback.format_exc())
        return False

def main():
    logging.info("Starting BMR fixing script...")
    
    # BMRs to fix
    bmrs_to_fix = ['BMR20250010', 'BMR20250011', 'BMR20250012']
    
    # Process each BMR
    for bmr_number in bmrs_to_fix:
        logging.info('-' * 50)
        logging.info(f"Fixing BMR {bmr_number}")
        success = fix_bmr_dispensing(bmr_number)
        if success:
            logging.info(f"Successfully fixed BMR {bmr_number}")
        else:
            logging.error(f"Failed to fix BMR {bmr_number}")
        logging.info('-' * 50)
    
    logging.info("Script completed")

if __name__ == "__main__":
    main()
