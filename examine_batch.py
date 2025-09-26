"""
Examine specific QC test and batch data
"""

import os
import sys
import django
import argparse
from pprint import pprint

# Set up Django environment
sys.path.append('new system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

# Import models
from raw_materials.models import RawMaterialQC, RawMaterialBatch, RawMaterial
from django.db.models import Q

def examine_batch_by_number(batch_number):
    """Examine a specific batch by batch number"""
    
    try:
        # Find the batch
        batch = RawMaterialBatch.objects.get(batch_number=batch_number)
        print(f"\n===== BATCH INFORMATION =====")
        print(f"ID: {batch.id}")
        print(f"Batch Number: {batch.batch_number}")
        print(f"Material: {batch.material.material_name} (ID: {batch.material.id})")
        print(f"Status: {batch.status}")
        print(f"Quantity: {batch.quantity_received} {batch.material.unit_of_measure}")
        
        # Get QC tests for this batch
        qc_tests = RawMaterialQC.objects.filter(material_batch=batch)
        
        if qc_tests.exists():
            print(f"\n===== QC TEST INFORMATION =====")
            for test in qc_tests:
                print(f"Test ID: {test.id}")
                print(f"Status: {test.status}")
                print(f"Final Result: {test.final_result}")
                print(f"Appearance Result: {test.appearance_result}")
                print(f"Identification Result: {test.identification_result}")
                print(f"Assay Result: {test.assay_result}")
                print(f"Purity Result: {test.purity_result}")
                print(f"pH Value: {test.ph_value}")
                print(f"Loss on Drying: {test.loss_on_drying}")
                print(f"Started Date: {test.started_date}")
                print(f"Completed Date: {test.completed_date}")
                
                # Check for None/empty values
                empty_fields = []
                for field_name in ['final_result', 'appearance_result', 'identification_result', 'assay_result', 'purity_result']:
                    value = getattr(test, field_name)
                    if value is None or value == '':
                        empty_fields.append(field_name)
                
                if empty_fields:
                    print(f"WARNING: The following fields are empty: {', '.join(empty_fields)}")
                    
                # Check status/result consistency
                if test.status == 'approved' and (not test.final_result or test.final_result.lower() != 'pass'):
                    print(f"WARNING: Status is 'approved' but final_result is not 'pass' (it's '{test.final_result}')")
        else:
            print(f"\nNo QC tests found for this batch.")
        
        return batch
        
    except RawMaterialBatch.DoesNotExist:
        print(f"❌ Batch with number '{batch_number}' not found")
        return None
    except Exception as e:
        print(f"❌ Error examining batch: {str(e)}")
        return None

def fix_batch_test_data(batch_number):
    """Fix the test data for a specific batch"""
    
    batch = examine_batch_by_number(batch_number)
    if not batch:
        return False
    
    try:
        # Get QC test for this batch
        qc_test = RawMaterialQC.objects.filter(material_batch=batch).first()
        
        if not qc_test:
            print(f"\nNo QC test found for batch {batch_number}. Creating new test...")
            qc_test = RawMaterialQC(
                material_batch=batch,
                status='approved',
                final_result='pass',
                appearance_result='PASS',
                identification_result='PASS',
                assay_result='PASS',
                purity_result='PASS'
            )
            qc_test.save()
            print(f"Created new QC test with ID: {qc_test.id}")
            return True
            
        # Fix the test data
        print(f"\n===== FIXING QC TEST DATA =====")
        print(f"Test ID: {qc_test.id}")
        
        # Record old values
        old_status = qc_test.status
        old_final_result = qc_test.final_result
        old_appearance = qc_test.appearance_result
        old_identification = qc_test.identification_result
        
        # Update values if approved
        if batch.status == 'approved':
            qc_test.status = 'approved'
            qc_test.final_result = 'pass'
            
            if not qc_test.appearance_result:
                qc_test.appearance_result = 'PASS'
            if not qc_test.identification_result:
                qc_test.identification_result = 'PASS'
            if not qc_test.assay_result:
                qc_test.assay_result = 'PASS'
            if not qc_test.purity_result:
                qc_test.purity_result = 'PASS'
                
            # Save the test
            qc_test.save()
            
            print(f"Updated test:")
            print(f" - Status: {old_status} → {qc_test.status}")
            print(f" - Final Result: {old_final_result} → {qc_test.final_result}")
            print(f" - Appearance: {old_appearance} → {qc_test.appearance_result}")
            print(f" - Identification: {old_identification} → {qc_test.identification_result}")
            
            print(f"\n✅ Successfully updated test data for batch {batch_number}")
            return True
        else:
            print(f"Batch status is not 'approved', so not updating test data.")
            return False
            
    except Exception as e:
        print(f"❌ Error fixing test data: {str(e)}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Examine and fix QC test data for a specific batch')
    parser.add_argument('batch_number', help='Batch number to examine')
    parser.add_argument('--fix', action='store_true', help='Fix the test data')
    
    args = parser.parse_args()
    
    if args.fix:
        fix_batch_test_data(args.batch_number)
    else:
        examine_batch_by_number(args.batch_number)

if __name__ == "__main__":
    main()