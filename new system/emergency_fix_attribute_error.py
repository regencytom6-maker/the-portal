import os
import sys
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kpi.settings')
django.setup()

from raw_materials.models import RawMaterial, RawMaterialBatch, RawMaterialQC

def check_batch_attributes():
    """
    Check if RawMaterialBatch objects have the required attributes
    """
    print("Checking RawMaterialBatch attributes...")
    batch = RawMaterialBatch.objects.first()
    if batch:
        print(f"Batch ID: {batch.id}")
        print(f"Batch attributes: {dir(batch)}")
        print(f"Batch fields: {[field.name for field in RawMaterialBatch._meta.fields]}")
        
        # Check for 'manufacturer' attribute specifically
        if hasattr(batch, 'manufacturer'):
            print("'manufacturer' attribute exists")
        else:
            print("'manufacturer' attribute does NOT exist")
        
        # Check for 'supplier' attribute
        if hasattr(batch, 'supplier'):
            print("'supplier' attribute exists")
        else:
            print("'supplier' attribute does NOT exist")
    else:
        print("No RawMaterialBatch objects found")

def fix_api_batch_detail():
    """
    Fix the api_batch_detail function in missing_views.py
    """
    import inspect
    from raw_materials.missing_views import api_batch_detail
    
    print("Checking api_batch_detail function...")
    source = inspect.getsource(api_batch_detail)
    
    if "batch.manufacturer" in source:
        print("WARNING: 'batch.manufacturer' reference found in api_batch_detail function!")
        print("This needs to be fixed in the source code.")
        print("Replace: 'manufacturer': batch.manufacturer or batch.supplier,")
        print("With:    'manufacturer': batch.supplier,")
    else:
        print("No 'batch.manufacturer' reference found - function may have been fixed already")

if __name__ == "__main__":
    print("Running emergency fix for RawMaterialBatch AttributeError...")
    check_batch_attributes()
    print("\n" + "-" * 40 + "\n")
    fix_api_batch_detail()