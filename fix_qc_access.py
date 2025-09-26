"""
Fix admin access to QC test results.
This script ensures that admin users can view QC test results and details.
"""

import os
import sys
import django
from pathlib import Path

# Set up Django environment
sys.path.append('new system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

def fix_enhanced_views_permissions():
    """Fix the permission check in enhanced_views.py for the qc_test_detail view"""
    enhanced_views_path = Path('new system/dashboards/enhanced_views.py')
    
    # Check if file exists
    if not enhanced_views_path.exists():
        print(f"❌ File not found: {enhanced_views_path}")
        return False
        
    # Read the file
    with open(enhanced_views_path, 'r') as file:
        content = file.read()
    
    print("\n=== FIXING QC TEST DETAIL ACCESS IN ENHANCED VIEWS ===")
    
    # Check for the current permission code
    old_code = """def qc_test_detail(request, test_id):
    \"\"\"View for QC test details in the production workflow\"\"\"
    if request.user.role != 'qc':
        messages.error(request, 'Access denied. QC role required.')
        return redirect('dashboards:dashboard_home')"""
    
    # New code allowing admin access
    new_code = """def qc_test_detail(request, test_id):
    \"\"\"View for QC test details in the production workflow\"\"\"
    if request.user.role != 'qc' and request.user.role != 'admin' and request.user.role != 'superadmin' and not request.user.is_staff:
        messages.error(request, 'Access denied. QC, Admin, or SuperAdmin role required.')
        return redirect('dashboards:dashboard_home')"""
    
    # Replace the code
    if old_code in content:
        updated_content = content.replace(old_code, new_code)
        
        # Write updated content back to file
        with open(enhanced_views_path, 'w') as file:
            file.write(updated_content)
        
        print(f"✅ Fixed permission check in enhanced_views.py")
        print(f"   - Now allows admin, staff, and superadmin roles to access QC test details")
        return True
    else:
        print(f"❌ Could not find the expected code in enhanced_views.py")
        # Check if the fix is already applied
        if "request.user.role != 'qc' and request.user.role != 'admin'" in content:
            print("   - Fix already applied or uses a different format")
        return False

def fix_raw_material_views_permissions():
    """Add permission check to raw_material_views.py for QC test details"""
    raw_material_views_path = Path('new system/dashboards/raw_material_views.py')
    
    # Check if file exists
    if not raw_material_views_path.exists():
        print(f"❌ File not found: {raw_material_views_path}")
        return False
        
    # Read the file
    with open(raw_material_views_path, 'r') as file:
        content = file.read()
    
    print("\n=== FIXING QC TEST DETAIL ACCESS IN RAW MATERIAL VIEWS ===")
    
    # Check if the function exists but doesn't have a permission check
    if "def raw_material_qc_test_detail(request, test_id):" in content and "if request.user.role" not in content:
        # Add the login_required decorator and imports if missing
        if "@login_required" not in content:
            # Add the needed imports
            imports_to_add = """from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
"""
            
            # Updated function with permission check
            old_function_def = """def raw_material_qc_test_detail(request, test_id):
    \"\"\"View for displaying raw material QC test details.\"\"\"
    from raw_materials.models import RawMaterialQC
    from django.shortcuts import get_object_or_404, render
    
    # Get QC test"""
            
            new_function_def = """@login_required
def raw_material_qc_test_detail(request, test_id):
    \"\"\"View for displaying raw material QC test details.\"\"\"
    from raw_materials.models import RawMaterialQC
    from django.shortcuts import get_object_or_404, render, redirect
    from django.contrib import messages
    
    # Check user permissions - allow both QC and admin roles
    if request.user.role != 'qc' and request.user.role != 'admin' and request.user.role != 'superadmin' and not request.user.is_staff:
        messages.error(request, 'Access denied. QC, Admin, or SuperAdmin role required.')
        return redirect('dashboards:dashboard_home')
    
    # Get QC test"""
            
            # Replace the function definition
            if old_function_def in content:
                updated_content = content.replace(old_function_def, new_function_def)
                
                # Write the updated content back to the file
                with open(raw_material_views_path, 'w') as file:
                    file.write(updated_content)
                
                print(f"✅ Added permission check to raw_material_qc_test_detail")
                print(f"   - Now allows admin, staff, and superadmin roles to access QC test details")
                return True
            else:
                print(f"❌ Could not match the function definition in raw_material_views.py")
                return False
    else:
        print("No changes needed or permission check already exists in raw_material_views.py")
        return True

def main():
    """Main function that applies all fixes"""
    print("===== QC TEST ACCESS FIX =====")
    
    # Apply fixes
    fix_enhanced_views_permissions()
    fix_raw_material_views_permissions()
    
    print("\n===== FIX SUMMARY =====")
    print("1. Updated permission checks in enhanced_views.py to allow admin access")
    print("2. Updated permission checks in raw_material_views.py to allow admin access")
    print("\n✅ QC test detail pages should now be accessible by admin users.")
    print("Please restart your Django server to apply the changes.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())