"""
Fix all references to 'test.' variable in the template
"""

import os
from pathlib import Path

def fix_template():
    """Replace all occurrences of test. with qc_test. in the template"""
    
    template_path = Path('new system/templates/raw_materials/qc_test_detail.html')
    
    if not template_path.exists():
        print(f"Template not found at {template_path}")
        return False
    
    # Read the template content
    content = template_path.read_text()
    
    # Count occurrences before replacement
    test_count_before = content.count('test.')
    
    # Replace all occurrences of test. with qc_test.
    updated_content = content.replace('test.', 'qc_test.')
    
    # Write the updated content back
    template_path.write_text(updated_content)
    
    # Count occurrences after replacement
    test_count_after = updated_content.count('test.')
    qc_test_count_after = updated_content.count('qc_test.')
    
    print(f"Template update results:")
    print(f"- References to 'test.' before: {test_count_before}")
    print(f"- References to 'test.' after: {test_count_after}")
    print(f"- References to 'qc_test.' after: {qc_test_count_after}")
    
    print("\n✅ Template has been updated to use 'qc_test.' consistently")
    return True

if __name__ == "__main__":
    fix_template()