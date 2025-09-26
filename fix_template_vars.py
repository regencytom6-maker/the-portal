"""
Update the qc_test_detail.html template to handle both qc_test and test variable names.
This ensures it works correctly regardless of which view renders it.
"""

import os
import sys
import re
from pathlib import Path

def update_template():
    """Update the QC test detail template to handle both variable names"""
    
    template_path = Path('new system/templates/raw_materials/qc_test_detail.html')
    
    if not template_path.exists():
        print(f"Template not found at {template_path}")
        return False
    
    # Read the template
    content = template_path.read_text()
    
    # Add a variable assignment at the beginning of the content block
    # This assigns test = qc_test if test is not defined
    assign_statement = '{% block content %}\n{% with test=test|default:qc_test qc_test=qc_test|default:test %}'
    closing_statement = '{% endwith %}\n{% endblock %}'
    
    # Replace the opening block content tag
    content = content.replace('{% block content %}', assign_statement)
    # Replace the closing block content tag
    content = content.replace('{% endblock %}', closing_statement)
    
    # Write the updated content back to the file
    template_path.write_text(content)
    
    print(f"✅ Successfully updated template to handle both variable names")
    return True

if __name__ == "__main__":
    update_template()