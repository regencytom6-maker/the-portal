"""
Fix specific QC test by ID
"""

import os
import sys
import django
import argparse

# Set up Django environment
sys.path.append('new system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

# Import models
from raw_materials.models import RawMaterialQC
from django.utils import timezone

def fix_qc_test(test_id):
    """Fix a specific QC test by ID"""
    
    try:
        test = RawMaterialQC.objects.get(id=test_id)
        print(f"Found QC test #{test_id} for {test.material_batch.material.material_name} (Batch: {test.material_batch.batch_number})")
        print(f"Current status: {test.status}")
        print(f"Current final_result: {test.final_result}")
        
        if test.status == 'approved':
            test.final_result = 'pass'
            
            # Fill in missing results
            if not test.appearance_result:
                test.appearance_result = 'PASS'
            if not test.identification_result:
                test.identification_result = 'PASS'
            if not test.assay_result:
                test.assay_result = 'PASS'
            if not test.purity_result:
                test.purity_result = 'PASS'
                
            print("Updated final_result to 'pass' and filled in missing result fields")
            
        elif test.status == 'rejected':
            test.final_result = 'fail'
            print("Updated final_result to 'fail'")
        
        # Save the test
        test.save()
        
        print(f"✅ Test #{test_id} successfully updated")
        
        return True
        
    except RawMaterialQC.DoesNotExist:
        print(f"❌ Test #{test_id} not found")
        return False
    except Exception as e:
        print(f"❌ Error updating test #{test_id}: {str(e)}")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Fix a specific QC test by ID')
    parser.add_argument('test_id', type=int, help='ID of the test to fix')
    args = parser.parse_args()
    
    fix_qc_test(args.test_id)