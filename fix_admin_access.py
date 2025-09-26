"""
Fix admin access to raw material detail pages.
This script modifies the permission check in the material_detail view
to allow admin users to access material detail pages.
"""

import os
import sys
from pathlib import Path

def fix_admin_access_to_material_details():
    """Fix the permission check in the material_detail view to allow admin access"""
    views_path = 'new system/raw_materials/views.py'
    
    # Check if file exists
    if not os.path.exists(views_path):
        print(f"Error: Views file not found at {views_path}")
        return False
    
    with open(views_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    print("\n=== FIXING ADMIN ACCESS TO MATERIAL DETAILS ===")
    
    # Current access restriction code
    old_code = """        if request.user.role not in ['store_manager', 'admin', 'qc']:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Access denied. Store Manager role required.'})
            messages.error(request, 'Access denied. Store Manager role required.')
            return redirect('dashboards:dashboard_home')"""
    
    # New code that allows admin and staff access
    new_code = """        if not (request.user.role in ['store_manager', 'admin', 'qc', 'superadmin'] or request.user.is_staff):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Access denied. Store Manager, QC, or Admin role required.'})
            messages.error(request, 'Access denied. Store Manager, QC, or Admin role required.')
            return redirect('dashboards:dashboard_home')"""
    
    # Replace the code
    if old_code in content:
        updated_content = content.replace(old_code, new_code)
        
        # Write updated content back to file
        with open(views_path, 'w', encoding='utf-8') as file:
            file.write(updated_content)
        
        print(f"✅ Fixed permission check in {views_path}")
        print(f"   - Now allows admin, staff, and all appropriate roles to access material details")
        return True
    else:
        print(f"❌ Could not find the expected code in {views_path}")
        print("You may need to manually update the permission check.")
        return False

def fix_error_messages():
    """Update all 'Store Manager role required' messages to include Admin role"""
    views_path = 'new system/raw_materials/views.py'
    
    # Check if file exists
    if not os.path.exists(views_path):
        print(f"Error: Views file not found at {views_path}")
        return False
    
    with open(views_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    print("\n=== UPDATING ERROR MESSAGES ===")
    
    # Replace all error messages to include Admin role
    old_message = "Access denied. Store Manager role required."
    new_message = "Access denied. Store Manager, QC, or Admin role required."
    
    if old_message in content:
        updated_content = content.replace(old_message, new_message)
        
        # Write updated content back to file
        with open(views_path, 'w', encoding='utf-8') as file:
            file.write(updated_content)
        
        print(f"✅ Updated error messages in {views_path}")
        print(f"   - Changed from '{old_message}' to '{new_message}'")
        return True
    else:
        print(f"❌ Could not find the error message in {views_path}")
        return False

def main():
    """Main function to execute all fixes"""
    print("Starting admin access fix...")
    
    # Fix the permission check
    fix_admin_access_to_material_details()
    
    # Update error messages
    fix_error_messages()
    
    print("\n✅ Admin access fix complete!")
    print("Please restart your Django server to apply the changes.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())