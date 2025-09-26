"""
Script to fix the bmr_creation phase status for all BMRs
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

def fix_bmr_creation_phase():
    """Fix bmr_creation phase status for all BMRs"""
    bmrs = BMR.objects.all()
    print(f"Found {bmrs.count()} BMRs in the system")
    fixed_count = 0
    
    for bmr in bmrs:
        # Find the bmr_creation phase
        bmr_creation_phase = BatchPhaseExecution.objects.filter(
            bmr=bmr,
            phase__phase_name='bmr_creation'
        ).first()
        
        if bmr_creation_phase and bmr_creation_phase.status == 'pending':
            # Update to 'completed'
            bmr_creation_phase.status = 'completed'
            bmr_creation_phase.save()
            
            # Set regulatory_approval to pending
            regulatory_phase = BatchPhaseExecution.objects.filter(
                bmr=bmr,
                phase__phase_name='regulatory_approval'
            ).first()
            
            if regulatory_phase and regulatory_phase.status == 'not_ready':
                regulatory_phase.status = 'pending'
                regulatory_phase.save()
                
            fixed_count += 1
            print(f"Fixed phases for BMR: {bmr.batch_number}")
    
    print(f"\nFixed {fixed_count} BMRs")

if __name__ == "__main__":
    fix_bmr_creation_phase()