"""
Script to check the status of workflow phases for all BMRs
"""

import os
import sys
import django
from pathlib import Path

# Set up Django environment
sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

from bmr.models import BMR
from workflow.models import BatchPhaseExecution

def check_bmr_phases():
    """Check workflow phases for all BMRs"""
    bmrs = BMR.objects.all()
    print(f"Found {bmrs.count()} BMRs in the system")
    
    for bmr in bmrs:
        print(f"\nBMR: {bmr.batch_number} (Product: {bmr.product})")
        print(f"Status: {bmr.status}")
        
        # Get all phase executions for this BMR
        phase_executions = BatchPhaseExecution.objects.filter(bmr=bmr).order_by('phase__phase_order')
        
        print(f"Found {phase_executions.count()} phase executions")
        
        print("\nPhase Status:")
        print("-" * 50)
        print(f"{'Phase Name':<30} {'Status':<15} {'Order':<5}")
        print("-" * 50)
        
        for execution in phase_executions:
            print(f"{execution.phase.phase_name:<30} {execution.status:<15} {execution.phase.phase_order:<5}")

if __name__ == "__main__":
    check_bmr_phases()