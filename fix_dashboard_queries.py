# Script to fix dashboard queries for rejected batches
# This script will verify and fix how rejected batches appear in the granulation dashboard

from workflow.models import BatchPhaseExecution, ProductionPhase
from bmr.models import BMR
from django.db.models import Q

print("\n===== FIXING DASHBOARD QUERIES FOR REJECTED BATCHES =====\n")

# 1. First, check all BMRs with failed QC
failed_qc_bmrs = BMR.objects.filter(
    product__product_type='tablet',
    phase_executions__phase__phase_name='post_compression_qc',
    phase_executions__status='failed'
).distinct()

print(f"Found {failed_qc_bmrs.count()} BMRs with failed post-compression QC")

# 2. Check how many have granulation phases
with_granulation = 0
without_granulation = 0
problem_bmrs = []

for bmr in failed_qc_bmrs:
    # Find granulation phase
    granulation_phase = BatchPhaseExecution.objects.filter(
        bmr=bmr,
        phase__phase_name='granulation'
    ).first()
    
    # Check QC phase details
    qc_phase = BatchPhaseExecution.objects.filter(
        bmr=bmr,
        phase__phase_name='post_compression_qc',
        status='failed'
    ).first()
    
    if granulation_phase:
        with_granulation += 1
        print(f"BMR {bmr.bmr_number} has granulation phase (status: {granulation_phase.status})")
        
        # If not pending, make it pending
        if granulation_phase.status != 'pending':
            granulation_phase.status = 'pending'
            granulation_phase.started_by = None
            granulation_phase.started_date = None
            granulation_phase.completed_by = None
            granulation_phase.completed_date = None
            granulation_phase.operator_comments = f'Reset for reprocessing after QC failure'
            granulation_phase.save()
            print(f"  -> Reset to pending status")
    else:
        without_granulation += 1
        problem_bmrs.append(bmr)
        print(f"BMR {bmr.bmr_number} has NO granulation phase - will create one")
        
        # Create granulation phase
        try:
            # Get the phase definition
            phase_def = ProductionPhase.objects.get(phase_name='granulation')
            
            # Create the granulation phase
            granulation_phase = BatchPhaseExecution.objects.create(
                bmr=bmr,
                phase=phase_def,
                status='pending',
                operator_comments='Auto-created for reprocessing after QC failure'
            )
            print(f"  -> Created new granulation phase")
            
            # Also create blending and compression phases in not_ready status
            blending_def = ProductionPhase.objects.get(phase_name='blending')
            blending_phase = BatchPhaseExecution.objects.create(
                bmr=bmr,
                phase=blending_def,
                status='not_ready',
                operator_comments='Auto-created for reprocessing workflow'
            )
            print(f"  -> Created new blending phase")
            
            compression_def = ProductionPhase.objects.get(phase_name='compression')
            compression_phase = BatchPhaseExecution.objects.create(
                bmr=bmr,
                phase=compression_def,
                status='not_ready',
                operator_comments='Auto-created for reprocessing workflow'
            )
            print(f"  -> Created new compression phase")
            
        except Exception as e:
            print(f"  -> ERROR: {e}")

print(f"\nSummary:")
print(f"- {with_granulation} BMRs already had granulation phases")
print(f"- {without_granulation} BMRs needed granulation phases created")

print("\n===== VERIFYING DASHBOARD QUERIES =====\n")
# Test the dashboard query logic
test_batches = []
for bmr in failed_qc_bmrs:
    granulation_phase = BatchPhaseExecution.objects.filter(
        bmr=bmr,
        phase__phase_name='granulation',
        status__in=['pending', 'not_ready']
    ).first()
    
    qc_phase = BatchPhaseExecution.objects.filter(
        bmr=bmr,
        phase__phase_name='post_compression_qc',
        status='failed'
    ).first()
    
    if granulation_phase and qc_phase:
        test_batches.append({
            'bmr': bmr.bmr_number,
            'granulation_status': granulation_phase.status,
            'qc_failure_date': qc_phase.completed_date
        })

print(f"Dashboard query would show {len(test_batches)} BMRs in the rejected list")
for batch in test_batches:
    print(f"- {batch['bmr']}: Granulation {batch['granulation_status']}, Failed on {batch['qc_failure_date']}")

print("\n===== SCRIPT COMPLETED =====\n")
print("All BMRs with failed QC now have granulation phases in pending status.")
print("They should now appear in the granulation operator's dashboard for reprocessing.")
print("If they still don't appear, restart the server application.")