"""
Fix inconsistent QC status fields - synchronizing status and final_result fields for display
"""

import os
import sys
import django
from pathlib import Path

# Set up Django environment
sys.path.append('new system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

# Import models
from raw_materials.models import RawMaterialQC, RawMaterialBatch
from django.utils import timezone

def fix_inconsistent_status():
    """Fix inconsistent status/final_result fields in QC tests"""
    
    # Get all QC tests
    all_tests = RawMaterialQC.objects.all().select_related('material_batch__material')
    print(f"Total QC tests: {all_tests.count()}")
    
    # Check for tests with mismatched status/final_result
    mismatched_tests = []
    
    for test in all_tests:
        status_result_mismatch = False
        
        # Check for approved status with non-pass final_result
        if test.status == 'approved':
            if not test.final_result or test.final_result.lower() != 'pass':
                mismatched_tests.append({
                    'test_id': test.id,
                    'batch_number': test.material_batch.batch_number,
                    'material_name': test.material_batch.material.material_name,
                    'status': test.status,
                    'final_result': test.final_result or 'None',
                    'issue': 'Status is approved but final_result is not pass'
                })
        
        # Check for uppercase PASS/FAIL values
        elif test.final_result and test.final_result.upper() in ['PASS', 'FAIL']:
            mismatched_tests.append({
                'test_id': test.id,
                'batch_number': test.material_batch.batch_number,
                'material_name': test.material_batch.material.material_name,
                'status': test.status,
                'final_result': test.final_result,
                'issue': 'Case sensitivity issue - needs to be lowercase'
            })
    
    # Display results
    if mismatched_tests:
        print(f"\nFound {len(mismatched_tests)} QC tests with display issues:")
        for issue in mismatched_tests:
            print(f"  - Test #{issue['test_id']} ({issue['status']}) for {issue['material_name']} (Batch: {issue['batch_number']})")
            print(f"    Issue: {issue['issue']} (final_result: {issue['final_result']})")
    else:
        print("\nNo QC tests with display issues found.")
    
    # Fix issues if found
    if mismatched_tests:
        confirm = input(f"\nFix all {len(mismatched_tests)} display issues? (y/n): ")
        
        if confirm.lower() != 'y':
            print("Operation cancelled.")
            return
        
        fixed_count = 0
        for issue in mismatched_tests:
            test_id = issue['test_id']
            try:
                test = RawMaterialQC.objects.get(id=test_id)
                
                # Fix case sensitivity issues
                if test.final_result and test.final_result.upper() in ['PASS', 'FAIL']:
                    old_value = test.final_result
                    test.final_result = test.final_result.lower()
                    print(f"Fixed case sensitivity: {old_value} → {test.final_result}")
                    
                # Fix status/result mismatch
                elif test.status == 'approved' and (not test.final_result or test.final_result.lower() != 'pass'):
                    old_value = test.final_result
                    test.final_result = 'pass'
                    print(f"Fixed status mismatch: {old_value} → pass (to match approved status)")
                    
                    # Also ensure other results are set
                    if not test.appearance_result:
                        test.appearance_result = "PASS"
                    if not test.identification_result:
                        test.identification_result = "PASS"
                        
                # Save the test
                test.save()
                fixed_count += 1
                
            except Exception as e:
                print(f"Error fixing test #{test_id}: {str(e)}")
                
        print(f"\n✅ Successfully fixed {fixed_count} out of {len(mismatched_tests)} display issues.")

    return True

if __name__ == "__main__":
    print("===== QC TEST DISPLAY FIX =====")
    print("This script will fix inconsistent status/final_result fields for proper display.")
    print("")
    
    try:
        fix_inconsistent_status()
        print("\nOperation completed.")
    except KeyboardInterrupt:
        print("\nOperation cancelled.")
    except Exception as e:
        print(f"\nError: {str(e)}")