"""
QC Test Completion Verification Utility

This script checks for mismatches between QC test statuses and their material batch statuses.
It helps verify that QC test completion is working correctly.
"""

import os
import sys
import django
import logging
from datetime import datetime

# Set up Django environment
sys.path.append('new system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Import models after Django setup
from raw_materials.models import RawMaterialBatch, RawMaterialQC

def check_qc_test_batch_sync():
    """Check for synchronization issues between QC tests and material batches"""
    
    # Get all approved QC tests
    approved_tests = RawMaterialQC.objects.filter(status='approved')
    logger.info(f"Found {approved_tests.count()} approved QC tests")
    
    # Check if their batches are also approved
    mismatches = []
    for test in approved_tests:
        # Skip batches that are depleted or disposed - these are special cases
        # where the batch has been fully used or disposed of, so status should stay as is
        if test.material_batch.status in ['depleted', 'disposed', 'expired']:
            logger.info(f"Skipping batch {test.material_batch.batch_number} with status {test.material_batch.status} - this is an expected terminal state")
            continue
            
        if test.material_batch.status != 'approved':
            mismatches.append({
                'test_id': test.id,
                'test_status': test.status,
                'batch_id': test.material_batch.id,
                'batch_number': test.material_batch.batch_number,
                'batch_status': test.material_batch.status
            })
    
    # Get all rejected QC tests
    rejected_tests = RawMaterialQC.objects.filter(status='rejected')
    logger.info(f"Found {rejected_tests.count()} rejected QC tests")
    
    # Check if their batches are also rejected
    for test in rejected_tests:
        if test.material_batch.status != 'rejected':
            mismatches.append({
                'test_id': test.id,
                'test_status': test.status,
                'batch_id': test.material_batch.id,
                'batch_number': test.material_batch.batch_number,
                'batch_status': test.material_batch.status
            })
    
    # Report results
    if mismatches:
        logger.warning(f"Found {len(mismatches)} QC tests with status mismatch!")
        print("\n===== QC TEST STATUS MISMATCHES =====")
        print(f"Found {len(mismatches)} QC tests where status doesn't match batch status:")
        for i, mismatch in enumerate(mismatches, 1):
            print(f"{i}. Test #{mismatch['test_id']} status: {mismatch['test_status']} but " +
                  f"Batch #{mismatch['batch_id']} ({mismatch['batch_number']}) status: {mismatch['batch_status']}")
        print("\nThese tests need to be fixed to ensure proper synchronization.")
    else:
        logger.info("All QC tests and batches are properly synchronized!")
        print("\n✅ All QC tests and batches are properly synchronized!")
    
    return mismatches

def fix_mismatched_tests(auto_fix=False):
    """Fix mismatched tests by updating batch status to match test status"""
    
    mismatches = check_qc_test_batch_sync()
    
    if not mismatches:
        return
        
    if auto_fix:
        print("\n===== APPLYING AUTOMATIC FIXES =====")
        fixed_count = 0
        
        for mismatch in mismatches:
            test_id = mismatch['test_id']
            test = RawMaterialQC.objects.get(id=test_id)
            batch = test.material_batch
            
            # Update batch status to match test status
            old_status = batch.status
            batch.status = test.status
            
            # Update additional fields based on status
            if test.status == 'approved':
                if not batch.approved_date:
                    batch.approved_date = datetime.now()
                if not batch.approved_by and test.completed_by:
                    batch.approved_by = test.completed_by
            elif test.status == 'rejected':
                if not batch.rejection_date:
                    batch.rejection_date = datetime.now()
                if not batch.rejected_by and test.completed_by:
                    batch.rejected_by = test.completed_by
                    
            # Save the changes
            batch.save()
            fixed_count += 1
            
            print(f"Fixed Batch #{batch.id} ({batch.batch_number}): {old_status} → {batch.status}")
            
        print(f"\n✅ Fixed {fixed_count} mismatched tests")
    else:
        print("\nTo automatically fix these mismatches, run this script with the --fix option:")
        print("    python verify_qc_completion.py --fix")

def main():
    """Main function"""
    print("===== QC TEST COMPLETION VERIFICATION UTILITY =====")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check if auto-fix option is enabled
    auto_fix = '--fix' in sys.argv
    
    # Check and potentially fix mismatches
    fix_mismatched_tests(auto_fix)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
