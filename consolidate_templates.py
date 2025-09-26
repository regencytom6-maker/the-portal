"""
Consolidate QC test detail templates to use a single template and update views to reference it.
"""

import os
import sys
import shutil
from pathlib import Path

# Define paths
base_path = Path('new system')
raw_materials_template_path = base_path / 'templates' / 'raw_materials' / 'qc_test_detail.html'
dashboards_template_path = base_path / 'templates' / 'dashboards' / 'qc_test_detail.html'
raw_materials_app_template_path = base_path / 'raw_materials' / 'templates' / 'raw_materials' / 'qc_test_detail.html'

# Files to check for references to templates
files_to_check = [
    base_path / 'raw_materials' / 'missing_views.py',
    base_path / 'raw_materials' / 'views.py',
    base_path / 'raw_materials' / 'views_part2.py',
    base_path / 'dashboards' / 'raw_material_views.py',
    base_path / 'dashboards' / 'enhanced_views.py',
]

def check_templates():
    """Check if the templates exist"""
    templates = [
        raw_materials_template_path,
        dashboards_template_path,
        raw_materials_app_template_path
    ]
    
    found_templates = []
    
    for template_path in templates:
        if template_path.exists():
            print(f"✓ Found template: {template_path}")
            found_templates.append(template_path)
        else:
            print(f"✗ Template not found: {template_path}")
    
    return found_templates

def consolidate_templates(found_templates):
    """Consolidate templates to use a single one"""
    if not found_templates:
        print("No templates found to consolidate!")
        return False
    
    # Choose the raw_materials template as the master if it exists
    master_template = None
    for template in found_templates:
        if 'raw_materials' in str(template) and 'templates/raw_materials' in str(template):
            master_template = template
            break
    
    # If raw_materials template doesn't exist, use the first one found
    if not master_template and found_templates:
        master_template = found_templates[0]
    
    if not master_template:
        print("No master template found!")
        return False
    
    print(f"\nUsing {master_template} as the master template")
    
    # Read the master template content
    master_content = master_template.read_text()
    
    # Make sure the master template uses qc_test variable consistently
    if 'test.' in master_content:
        print("Updating master template to use qc_test consistently...")
        master_content = master_content.replace('test.', 'qc_test.')
        master_template.write_text(master_content)
    
    # Copy master template to other locations if they don't exist
    if raw_materials_template_path != master_template and not raw_materials_template_path.exists():
        print(f"Creating {raw_materials_template_path}...")
        raw_materials_template_path.parent.mkdir(parents=True, exist_ok=True)
        raw_materials_template_path.write_text(master_content)
    
    return True

def update_views():
    """Update all view files to use the consistent template path"""
    template_path = 'raw_materials/qc_test_detail.html'
    
    for file_path in files_to_check:
        if not file_path.exists():
            print(f"View file not found: {file_path}")
            continue
        
        content = file_path.read_text()
        
        # Check if the file references dashboards/qc_test_detail.html
        if 'dashboards/qc_test_detail.html' in content:
            print(f"Updating template reference in {file_path}...")
            updated_content = content.replace(
                'dashboards/qc_test_detail.html', 
                template_path
            )
            file_path.write_text(updated_content)
            print(f"✓ Updated {file_path}")
        
        # Also make sure the context includes both test and qc_test variables
        if "'qc_test'" in content and "'test'" not in content:
            print(f"Adding 'test' variable to context in {file_path}...")
            updated_content = content.replace(
                "'qc_test': qc_test,", 
                "'qc_test': qc_test, 'test': qc_test,"
            )
            file_path.write_text(updated_content)
            print(f"✓ Added test variable to {file_path}")

if __name__ == "__main__":
    print("===== CONSOLIDATING QC TEST TEMPLATES =====\n")
    
    # Check for templates
    found_templates = check_templates()
    
    # Consolidate templates
    if consolidate_templates(found_templates):
        # Update views to reference the consistent template
        update_views()
        print("\n✅ Template consolidation complete!")
        print("\nPlease restart your Django server to apply the changes.")
    else:
        print("\n❌ Failed to consolidate templates.")