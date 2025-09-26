"""
More detailed check of template references
"""

import os
import re
from pathlib import Path

def check_template_in_detail():
    """Detailed check of template references"""
    
    template_path = Path('new system/templates/raw_materials/qc_test_detail.html')
    
    if not template_path.exists():
        print(f"Template not found at {template_path}")
        return False
    
    # Read the template content
    content = template_path.read_text()
    
    # Find all references to test.* and qc_test.*
    test_refs = re.findall(r'test\.[a-zA-Z_]+', content)
    qc_test_refs = re.findall(r'qc_test\.[a-zA-Z_]+', content)
    
    print(f"Detailed template references:")
    
    print("\nTest references:")
    for ref in test_refs:
        print(f"- {ref}")
    
    print("\nQC Test references:")
    for ref in qc_test_refs:
        print(f"- {ref}")
    
    # Create a manual fix for the template
    lines = content.splitlines()
    fixed_lines = []
    for line in lines:
        if "test." in line and "qc_test" not in line:
            print(f"\nLine to fix: {line}")
            fixed_line = line.replace("test.", "qc_test.")
            print(f"Fixed line: {fixed_line}")
            fixed_lines.append(fixed_line)
        else:
            fixed_lines.append(line)
    
    # Write the fixed content
    fixed_content = "\n".join(fixed_lines)
    template_path.write_text(fixed_content)
    
    print("\n✅ Template has been manually fixed to use 'qc_test.' consistently")
    return True

if __name__ == "__main__":
    check_template_in_detail()