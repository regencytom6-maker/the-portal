"""
Check the current template to ensure it's consistent
"""

import os
from pathlib import Path

def print_current_template():
    """Print the current template content to check its state"""
    
    template_path = Path('new system/templates/raw_materials/qc_test_detail.html')
    
    if not template_path.exists():
        print(f"Template not found at {template_path}")
        return False
    
    # Read the template content
    content = template_path.read_text()
    
    # Count occurrences of each variable
    test_count = content.count('test.')
    qc_test_count = content.count('qc_test.')
    
    print(f"Current template state:")
    print(f"- References to 'test.' variable: {test_count}")
    print(f"- References to 'qc_test.' variable: {qc_test_count}")
    
    if test_count > 0:
        print(f"\nThe template still contains {test_count} references to 'test.' variable that should be changed to 'qc_test.'")
    else:
        print("\nThe template is using 'qc_test.' consistently. Should work now!")
    
    return True

if __name__ == "__main__":
    print_current_template()