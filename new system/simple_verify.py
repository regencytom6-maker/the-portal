# simple_verify.py
import os
import django
import sys

print("Script starting...")
sys.stdout.flush()

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

from raw_materials.dispensing_utils import update_material_quantities
from raw_materials.models import MaterialDispensingItem

# Get a dispensing item that's not dispensed yet
item = MaterialDispensingItem.objects.filter(is_dispensed=False).first()
if not item:
    print("No pending dispensing items found")
    sys.exit(0)

print(f"Found item: {item.id}, Material: {item.bmr_material.material_name if item.bmr_material else 'None'}")
print(f"Batch: {item.material_batch.batch_number if item.material_batch else 'None'}")
print(f"Required: {item.required_quantity}, Dispensed: {item.dispensed_quantity}")
print(f"Is Dispensed: {item.is_dispensed}")

# Get the batch
batch = item.material_batch
if not batch:
    print("No batch associated with this item")
    sys.exit(0)
    
print(f"Batch current quantity: {batch.quantity_remaining}")

# Update the quantities
print("Updating quantities...")
try:
    success = update_material_quantities(item)
    
    if success:
        print("Successfully updated quantities")
        
        # Check if the batch quantity was reduced
        batch.refresh_from_db()
        print(f"Batch new quantity: {batch.quantity_remaining}")
        
        # Check if the item was marked as dispensed
        item.refresh_from_db()
        print(f"Item is now dispensed: {item.is_dispensed}")
    else:
        print("Failed to update quantities")
except Exception as e:
    print(f"Error updating quantities: {str(e)}")
    import traceback
    print(traceback.format_exc())

print("Script completed")
