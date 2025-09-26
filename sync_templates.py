"""
Synchronize all QC test detail templates to ensure they all use qc_test consistently
and have the same content.
"""

import os
import sys
from pathlib import Path
import difflib

# Define paths
base_path = Path('new system')
raw_materials_template_path = base_path / 'templates' / 'raw_materials' / 'qc_test_detail.html'
dashboards_template_path = base_path / 'templates' / 'dashboards' / 'qc_test_detail.html'
raw_materials_app_template_path = base_path / 'raw_materials' / 'templates' / 'raw_materials' / 'qc_test_detail.html'

def check_and_sync_templates():
    """Check all templates and synchronize them"""
    template_paths = [
        raw_materials_template_path,
        dashboards_template_path,
        raw_materials_app_template_path
    ]
    
    # Find which templates exist
    existing_templates = []
    for path in template_paths:
        if path.exists():
            existing_templates.append(path)
            print(f"Found template: {path}")
    
    if not existing_templates:
        print("No templates found!")
        return
    
    # Choose the raw_materials template as the master if it exists
    master_template = raw_materials_template_path if raw_materials_template_path in existing_templates else existing_templates[0]
    print(f"\nUsing {master_template} as the master template")
    
    # Read the master template content
    master_content = master_template.read_text()
    
    # Fix the master template if it contains test. references
    if 'test.' in master_content:
        print("Updating master template to use qc_test consistently...")
        fixed_content = master_content.replace('test.', 'qc_test.')
        master_template.write_text(fixed_content)
        master_content = fixed_content
        print(f"✓ Updated {master_template} to use qc_test consistently")
    
    # Copy master content to other templates
    for path in existing_templates:
        if path != master_template:
            print(f"\nChecking {path}...")
            current_content = path.read_text()
            
            # Compare contents
            if current_content != master_content:
                print(f"Content differs, updating {path}...")
                path.write_text(master_content)
                print(f"✓ Updated {path} to match the master template")
            else:
                print(f"✓ {path} already matches the master template")
    
    print("\n✅ All templates are now synchronized!")

def ensure_dashboards_uses_raw_materials_template():
    """Update dashboards views to use raw_materials template"""
    enhanced_views_path = base_path / 'dashboards' / 'enhanced_views.py'
    
    if enhanced_views_path.exists():
        content = enhanced_views_path.read_text()
        if 'dashboards/qc_test_detail.html' in content:
            print(f"Updating {enhanced_views_path} to use raw_materials template...")
            updated_content = content.replace(
                'dashboards/qc_test_detail.html',
                'raw_materials/qc_test_detail.html'
            )
            enhanced_views_path.write_text(updated_content)
            print(f"✓ Updated {enhanced_views_path}")

if __name__ == "__main__":
    print("===== SYNCHRONIZING QC TEST TEMPLATES =====\n")
    check_and_sync_templates()
    ensure_dashboards_uses_raw_materials_template()
    print("\nPlease restart your Django server to apply the changes.")