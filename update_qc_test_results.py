"""
Update test results for a specific QC test to fix display issues.
"""

import os
import sys
import django
import argparse
from pathlib import Path

# Set up Django environment
sys.path.append('new system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

# Import models
from raw_materials.models import RawMaterialQC, RawMaterialBatch

def list_empty_test_results():
    """List QC tests with empty or missing result fields"""
    
    # Get all QC tests
    all_tests = RawMaterialQC.objects.all().select_related('material_batch__material')
    print(f"Total QC tests: {all_tests.count()}")
    
    # Check for tests with missing data
    missing_data_tests = []
    
    for test in all_tests:
        missing_fields = []
        inconsistent_status = False
        
        # Check for missing fields
        if not test.appearance_result:
            missing_fields.append('appearance_result')
        if not test.identification_result:
            missing_fields.append('identification_result')
        if not test.final_result:
            missing_fields.append('final_result')
        
        # Check for inconsistent status
        if test.status == 'approved' and (not test.final_result or test.final_result.lower() == 'pending'):
            inconsistent_status = True
            if 'final_result' not in missing_fields:
                missing_fields.append('final_result (inconsistent with approved status)')
            
        if missing_fields or inconsistent_status:
            missing_data_tests.append({
                'test_id': test.id,
                'batch_number': test.material_batch.batch_number,
                'material_name': test.material_batch.material.material_name,
                'missing_fields': missing_fields,
                'status': test.status,
                'inconsistent_status': inconsistent_status
            })
    
    # Display results
    if missing_data_tests:
        print(f"\nFound {len(missing_data_tests)} QC tests with missing result data:")
        for issue in missing_data_tests:
            print(f"  - Test #{issue['test_id']} ({issue['status']}) for {issue['material_name']} (Batch: {issue['batch_number']})")
            print(f"    Missing fields: {', '.join(issue['missing_fields'])}")
    else:
        print("\nNo QC tests with missing result data found.")
    
    return missing_data_tests

def update_test_results(test_id, appearance="PASS", identification="PASS", assay="PASS", purity="PASS", final_result="pass"):
    """Update test results for a specific QC test"""
    
    try:
        # Get the QC test
        test = RawMaterialQC.objects.get(id=test_id)
        
        # Update fields
        if not test.appearance_result:
            test.appearance_result = appearance
            print(f"Updated appearance_result to {appearance}")
            
        if not test.identification_result:
            test.identification_result = identification
            print(f"Updated identification_result to {identification}")
            
        if not test.assay_result:
            test.assay_result = assay
            print(f"Updated assay_result to {assay}")
            
        if not test.purity_result:
            test.purity_result = purity
            print(f"Updated purity_result to {purity}")
            
        # Fix inconsistent status - if status is approved but final_result is not set or is pending
        if test.status == 'approved' and (not test.final_result or test.final_result.lower() == 'pending'):
            test.final_result = final_result
            print(f"Fixed inconsistent status: Updated final_result to {final_result} to match approved status")
        # If final_result is not set at all
        elif not test.final_result:
            test.final_result = final_result
            print(f"Updated final_result to {final_result}")
        
        # Save the test
        test.save()
        
        print(f"\n✅ Successfully updated Test #{test_id} for {test.material_batch.material.material_name} (Batch: {test.material_batch.batch_number})")
        
        return True
        
    except RawMaterialQC.DoesNotExist:
        print(f"❌ Test #{test_id} not found")
        return False
    except Exception as e:
        print(f"❌ Error updating test #{test_id}: {str(e)}")
        return False

def update_all_tests():
    """Update all tests with missing result data"""
    
    # Get tests with missing data
    missing_data_tests = list_empty_test_results()
    
    if not missing_data_tests:
        print("\nNo tests need updating.")
        return
    
    # Confirm update
    confirm = input(f"\nUpdate all {len(missing_data_tests)} tests with default PASS values? (y/n): ")
    
    if confirm.lower() != 'y':
        print("Operation cancelled.")
        return
    
    # Update each test
    updated_count = 0
    for test_info in missing_data_tests:
        test_id = test_info['test_id']
        success = update_test_results(test_id)
        if success:
            updated_count += 1
    
    print(f"\n✅ Successfully updated {updated_count} out of {len(missing_data_tests)} tests.")

def main():
    """Main function"""
    print("===== QC TEST RESULTS UPDATER =====")
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Update QC test results.')
    parser.add_argument('--test-id', type=int, help='ID of the test to update')
    parser.add_argument('--appearance', default='PASS', help='Appearance result value')
    parser.add_argument('--identification', default='PASS', help='Identification result value')
    parser.add_argument('--assay', default='PASS', help='Assay result value')
    parser.add_argument('--purity', default='PASS', help='Purity result value')
    parser.add_argument('--final-result', default='pass', help='Final result value')
    parser.add_argument('--list', action='store_true', help='List tests with missing data')
    parser.add_argument('--update-all', action='store_true', help='Update all tests with missing data')
    
    args = parser.parse_args()
    
    if args.list:
        list_empty_test_results()
    elif args.update_all:
        update_all_tests()
    elif args.test_id:
        update_test_results(
            args.test_id,
            args.appearance,
            args.identification,
            args.assay,
            args.purity,
            args.final_result
        )
    else:
        # Default to listing tests with missing data
        list_empty_test_results()
        print("\nTo update a specific test:")
        print("  python update_qc_test_results.py --test-id 123")
        print("\nTo update all tests with missing data:")
        print("  python update_qc_test_results.py --update-all")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())