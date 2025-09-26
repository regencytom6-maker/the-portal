"""
Analyze QC test and batch statuses in the system.
This script will print statistics about QC tests and batch statuses.
"""

import os
import sys
import django
from collections import Counter

# Set up Django environment
sys.path.append('new system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

# Import models
from raw_materials.models import RawMaterialQC, RawMaterialBatch

def analyze_qc_test_statuses():
    """Analyze QC test statuses"""
    print("\n===== QC TEST STATUS ANALYSIS =====")
    
    # Count tests by status
    qc_tests = RawMaterialQC.objects.all()
    total_tests = qc_tests.count()
    print(f"Total QC Tests: {total_tests}")
    
    status_counts = Counter(qc_tests.values_list('status', flat=True))
    for status, count in sorted(status_counts.items()):
        percentage = (count / total_tests) * 100 if total_tests > 0 else 0
        print(f"- {status}: {count} ({percentage:.1f}%)")
    
    # Count tests by result
    print("\nTests by Final Result:")
    result_counts = Counter(qc_tests.values_list('final_result', flat=True))
    for result, count in sorted(result_counts.items()):
        percentage = (count / total_tests) * 100 if total_tests > 0 else 0
        print(f"- {result or 'None'}: {count} ({percentage:.1f}%)")
        
def analyze_batch_statuses():
    """Analyze batch statuses"""
    print("\n===== BATCH STATUS ANALYSIS =====")
    
    # Count batches by status
    batches = RawMaterialBatch.objects.all()
    total_batches = batches.count()
    print(f"Total Material Batches: {total_batches}")
    
    status_counts = Counter(batches.values_list('status', flat=True))
    for status, count in sorted(status_counts.items()):
        percentage = (count / total_batches) * 100 if total_batches > 0 else 0
        print(f"- {status}: {count} ({percentage:.1f}%)")
        
def analyze_status_transitions():
    """Analyze common status transitions"""
    print("\n===== STATUS TRANSITION ANALYSIS =====")
    
    # Check for batches with mismatched QC test statuses
    print("\nBatches with QC test status mismatches:")
    
    # 1. Approved tests with non-approved batches
    approved_tests = RawMaterialQC.objects.filter(status='approved')
    mismatches = []
    
    for test in approved_tests:
        batch = test.material_batch
        if batch.status != 'approved' and batch.status not in ['depleted', 'disposed', 'expired']:
            mismatches.append((test, batch))
            
    if mismatches:
        print(f"Found {len(mismatches)} approved tests with non-approved batches:")
        for test, batch in mismatches:
            print(f"  - Test #{test.id} is approved but Batch #{batch.id} ({batch.batch_number}) is {batch.status}")
    else:
        print("All approved tests have properly approved batches (excluding depleted/disposed/expired)")
    
    # 2. Rejected tests with non-rejected batches
    rejected_tests = RawMaterialQC.objects.filter(status='rejected')
    mismatches = []
    
    for test in rejected_tests:
        batch = test.material_batch
        if batch.status != 'rejected':
            mismatches.append((test, batch))
            
    if mismatches:
        print(f"\nFound {len(mismatches)} rejected tests with non-rejected batches:")
        for test, batch in mismatches:
            print(f"  - Test #{test.id} is rejected but Batch #{batch.id} ({batch.batch_number}) is {batch.status}")
    else:
        print("\nAll rejected tests have properly rejected batches")
        
def analyze_quarantine_issues():
    """Analyze quarantine-related issues"""
    print("\n===== QUARANTINE STATUS ANALYSIS =====")
    
    # Count quarantined tests
    quarantined_tests = RawMaterialQC.objects.filter(status='quarantined')
    print(f"Total Quarantined Tests: {quarantined_tests.count()}")
    
    if quarantined_tests:
        print("\nQuarantined Test Details:")
        for test in quarantined_tests:
            batch = test.material_batch
            print(f"  - Test #{test.id} for Batch #{batch.id} ({batch.batch_number}) is quarantined")
            print(f"    Batch Status: {batch.status}")
            
    # Check for batches under quarantine
    quarantined_batches = RawMaterialBatch.objects.filter(status='under_quarantine')
    print(f"\nTotal Batches Under Quarantine: {quarantined_batches.count()}")
    
    if quarantined_batches:
        print("\nQuarantined Batch Details:")
        for batch in quarantined_batches:
            try:
                test = batch.qc_test
                test_status = test.status
            except:
                test_status = "No QC test found"
            
            print(f"  - Batch #{batch.id} ({batch.batch_number}) is under quarantine")
            print(f"    QC Test Status: {test_status}")
    
def analyze_in_progress_issues():
    """Analyze in-progress tests"""
    print("\n===== IN PROGRESS TESTS ANALYSIS =====")
    
    # Count in-progress tests
    in_progress_tests = RawMaterialQC.objects.filter(status='in_progress')
    print(f"Total In-Progress Tests: {in_progress_tests.count()}")
    
    if in_progress_tests:
        print("\nIn-Progress Test Details:")
        for test in in_progress_tests:
            batch = test.material_batch
            print(f"  - Test #{test.id} for Batch #{batch.id} ({batch.batch_number}) is in progress")
            print(f"    Batch Status: {batch.status}")
            print(f"    Started Date: {test.started_date or 'Not set'}")
            print(f"    Completed Date: {test.completed_date or 'Not completed'}")
            
            # Check for inconsistencies
            if test.completed_date and test.status == 'in_progress':
                print(f"    WARNING: Test is marked in_progress but has a completion date")

def main():
    """Main function"""
    print("===== QC TEST AND BATCH STATUS ANALYSIS =====")
    
    analyze_qc_test_statuses()
    analyze_batch_statuses()
    analyze_status_transitions()
    analyze_quarantine_issues()
    analyze_in_progress_issues()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())