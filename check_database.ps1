# Database Inspection Script
# This script helps check what's in the database for specific BMRs

Write-Host "Running Database Inspection Script..." -ForegroundColor Yellow
# Navigate to project directory
cd C:\Users\Administrator\kpi

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Enter Django shell
python manage.py shell << EOF
from workflow.models import BMR, BatchPhaseExecution, ProductionPhase
from django.utils import timezone
import sys

# Function to check BMR status
def check_bmr(bmr_number):
    print(f"\n{'=' * 50}")
    print(f"Checking BMR: {bmr_number}")
    print(f"{'=' * 50}")
    
    try:
        bmr = BMR.objects.get(bmr_number=bmr_number)
        print(f"BMR found: {bmr.bmr_number} - {bmr.batch_number}")
        print(f"Product: {bmr.product.product_name} - Type: {bmr.product.product_type}")
        print(f"Status: {bmr.status}")
        print(f"Last Modified: {bmr.last_modified_date}")
        
        # Check all phases for this BMR
        print("\nPhase Status:")
        print(f"{'Phase':<25} {'Status':<15} {'Started':<20} {'Completed':<20}")
        print('-' * 80)
        
        phases = BatchPhaseExecution.objects.filter(bmr=bmr).select_related('phase')
        for phase in phases:
            started = phase.started_date.strftime('%Y-%m-%d %H:%M') if phase.started_date else 'Not started'
            completed = phase.completed_date.strftime('%Y-%m-%d %H:%M') if phase.completed_date else 'Not completed'
            print(f"{phase.phase.phase_name:<25} {phase.status:<15} {started:<20} {completed:<20}")
            
        # Check for QC failures
        qc_failures = BatchPhaseExecution.objects.filter(
            bmr=bmr,
            phase__phase_name='post_compression_qc',
            status='failed'
        )
        
        if qc_failures.exists():
            print("\nFailed QC Tests:")
            for qc in qc_failures:
                print(f"QC ID: {qc.id} - Failed Date: {qc.completed_date} - Reason: {qc.operator_comments}")
        else:
            print("\nNo failed QC tests found.")
            
    except BMR.DoesNotExist:
        print(f"Error: BMR {bmr_number} not found in database.")
    except Exception as e:
        print(f"Error checking BMR: {str(e)}")

# Replace these with your actual BMR numbers to check
bmrs_to_check = ["BMR20250001", "BMR20250002"]

for bmr in bmrs_to_check:
    check_bmr(bmr)

print("\nDatabase inspection completed!")
EOF