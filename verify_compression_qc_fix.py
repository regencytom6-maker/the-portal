"""
Verification script for testing the post-compression QC workflow fix.
This script:
1. Checks if a BMR has a failed post-compression QC phase
2. Simulates completing the compression phase
3. Verifies that a new post-compression QC phase is created/activated
4. Ensures the workflow properly continues to QC and not directly to sorting
"""

import os
import sys
import django
from datetime import datetime, timedelta

# Set up Django environment
sys.path.append('c:/Users/KPI-DvOps/Desktop/New folder/new system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kpi.settings')
django.setup()

# Import models
from bmr.models import BMR
from workflow.models import BatchPhaseExecution, ProductionPhase
from accounts.models import CustomUser
from workflow.services import WorkflowService
from django.utils import timezone

# Test parameters
bmr_number_to_test = "BMR20250001"  # Replace with the BMR number you want to test

def main():
    print(f"Verifying compression-QC workflow for BMR {bmr_number_to_test}")
    
    # Find the BMR
    bmr = BMR.objects.filter(bmr_number=bmr_number_to_test).first()
    if not bmr:
        print(f"BMR {bmr_number_to_test} not found.")
        return
    
    print(f"\nBMR Information:")
    print(f"  - BMR Number: {bmr.bmr_number}")
    print(f"  - Batch Number: {bmr.batch_number}")
    print(f"  - Product: {bmr.product.product_name}")
    print(f"  - Product Type: {bmr.product.product_type}")
    
    # Find all phases for this BMR
    phases = BatchPhaseExecution.objects.filter(bmr=bmr).select_related('phase').order_by('phase__phase_order')
    
    print("\nCurrent Phases:")
    for phase in phases:
        print(f"  - {phase.phase.phase_name}: {phase.status}")
    
    # Check for compression phase
    compression_phase = phases.filter(phase__phase_name='compression').first()
    if not compression_phase:
        print("\nNo compression phase found. Creating one...")
        compression_def = ProductionPhase.objects.get(phase_name='compression')
        compression_phase = BatchPhaseExecution.objects.create(
            bmr=bmr,
            phase=compression_def,
            status='in_progress',
            started_by=CustomUser.objects.first(),
            started_date=timezone.now() - timedelta(hours=1)
        )
        print(f"Created compression phase with ID: {compression_phase.id}")
    elif compression_phase.status != 'in_progress':
        print(f"\nSetting compression phase to in_progress...")
        compression_phase.status = 'in_progress'
        compression_phase.started_by = CustomUser.objects.first()
        compression_phase.started_date = timezone.now() - timedelta(hours=1)
        compression_phase.save()
    
    # Check for post-compression QC phase
    qc_phases = phases.filter(phase__phase_name='post_compression_qc')
    
    print("\nPost-Compression QC Phases:")
    if qc_phases.exists():
        for qc in qc_phases:
            print(f"  - ID: {qc.id}, Status: {qc.status}")
    else:
        print("  No post-compression QC phases found.")
    
    # Simulate completing the compression phase
    print("\nSimulating completion of compression phase...")
    
    workflow_service = WorkflowService()
    result = workflow_service.complete_phase_execution(
        phase_execution_id=compression_phase.id,
        user=CustomUser.objects.first(),
        comments="Test completion for verification script"
    )
    
    print(f"Completion result: {result}")
    
    # Check the phases again to see what happened
    phases = BatchPhaseExecution.objects.filter(bmr=bmr).select_related('phase').order_by('phase__phase_order')
    
    print("\nPhases after compression completion:")
    for phase in phases:
        print(f"  - {phase.phase.phase_name}: {phase.status}")
    
    # Verify post-compression QC phase was properly activated
    qc_phases = phases.filter(phase__phase_name='post_compression_qc')
    
    print("\nPost-Compression QC Phases after completion:")
    if qc_phases.exists():
        for qc in qc_phases:
            print(f"  - ID: {qc.id}, Status: {qc.status}")
            
            if qc.status == 'pending':
                print("SUCCESS: Post-compression QC phase was properly activated!")
            else:
                print(f"WARNING: Post-compression QC phase has status {qc.status}, expected 'pending'")
    else:
        print("ERROR: No post-compression QC phases found after compression completion!")
    
    # Check if sorting phase was prematurely activated
    sorting_phase = phases.filter(phase__phase_name='sorting').first()
    if sorting_phase and sorting_phase.status == 'pending':
        print("\nWARNING: Sorting phase was prematurely activated! It should wait for QC to complete.")
    else:
        print("\nSUCCESS: Sorting phase was not prematurely activated.")

if __name__ == "__main__":
    main()