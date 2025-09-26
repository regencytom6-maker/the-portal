"""
Fix the QC test detail view to ensure the template has access to the correct variables
"""

import os
import sys
import django
from pathlib import Path

# Set up Django environment
sys.path.append('new system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

def fix_view():
    """Update the raw_material_views.py to ensure consistent variable names"""
    
    file_path = Path('new system/dashboards/raw_material_views.py')
    
    if not file_path.exists():
        print(f"View file not found at {file_path}")
        return False
    
    # Read the view file
    content = file_path.read_text()
    
    # Check if we need to update the context
    if "test': qc_test" not in content:
        # Update the context to include both test and qc_test variables
        updated_content = content.replace("'qc_test': qc_test,", "'qc_test': qc_test,\n        'test': qc_test,")
        
        # Write the updated content
        file_path.write_text(updated_content)
        print(f"✅ Successfully updated view to include both variable names")
    else:
        print("View already includes both variable names")
    
    return True

if __name__ == "__main__":
    fix_view()