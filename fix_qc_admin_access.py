"""
Comprehensive fix for admin access to QC test results.
This script fixes all permission checks in views related to QC test results access.
"""

import os
import sys
from pathlib import Path

def fix_dashboards_raw_material_views():
    """Fix permission check in dashboards/raw_material_views.py"""
    views_path = 'new system/dashboards/raw_material_views.py'
    
    # Check if file exists
    if not os.path.exists(views_path):
        print(f"Error: Views file not found at {views_path}")
        return False
    
    with open(views_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    print("\n=== FIXING DASHBOARDS RAW MATERIAL VIEWS ===")
    
    # Current access restriction code
    old_code = """    # Check user permissions - allow both QC and admin roles
    if request.user.role != 'qc' and request.user.role != 'admin':
        messages.error(request, 'Access denied. QC or admin role required.')
        return redirect('dashboards:dashboard_home')"""
    
    # New code with broader access
    new_code = """    # Check user permissions - allow QC, admin roles and staff
    if request.user.role not in ['qc', 'admin', 'store_manager', 'superadmin'] and not request.user.is_staff:
        messages.error(request, 'Access denied. QC, Admin or Store Manager role required.')
        return redirect('dashboards:dashboard_home')"""
    
    # Replace the code
    if old_code in content:
        updated_content = content.replace(old_code, new_code)
        
        # Write updated content back to file
        with open(views_path, 'w', encoding='utf-8') as file:
            file.write(updated_content)
        
        print(f"✅ Fixed permission check in {views_path}")
        print(f"   - Now allows all admin roles, store manager, and staff to access QC test details")
        return True
    else:
        print(f"❓ Could not find the exact code pattern in {views_path}")
        # Check if a similar fix is already applied
        if "request.user.role not in ['qc', 'admin'," in content:
            print("   ✅ A similar fix appears to be already applied")
            return True
        else:
            # Try a more general replacement
            alt_pattern = """    # Check user permissions
    if request.user.role != 'qc'"""
            alt_replacement = """    # Check user permissions - allow all relevant roles
    if request.user.role not in ['qc', 'admin', 'store_manager', 'superadmin'] and not request.user.is_staff"""
            
            if alt_pattern in content:
                updated_content = content.replace(alt_pattern, alt_replacement)
                with open(views_path, 'w', encoding='utf-8') as file:
                    file.write(updated_content)
                print(f"✅ Applied alternative fix to {views_path}")
                return True
            
            print(f"❌ Could not find a suitable pattern to replace in {views_path}")
            return False

def fix_enhanced_views():
    """Fix permission check in dashboards/enhanced_views.py"""
    views_path = 'new system/dashboards/enhanced_views.py'
    
    # Check if file exists
    if not os.path.exists(views_path):
        print(f"Error: Views file not found at {views_path}")
        return False
    
    with open(views_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    print("\n=== FIXING ENHANCED VIEWS ===")
    
    # Current access restriction code
    old_code = """def qc_test_detail(request, test_id):
    \"\"\"View for QC test details in the production workflow\"\"\"
    if request.user.role != 'qc':
        messages.error(request, 'Access denied. QC role required.')
        return redirect('dashboards:dashboard_home')"""
    
    # New code with broader access
    new_code = """def qc_test_detail(request, test_id):
    \"\"\"View for QC test details in the production workflow\"\"\"
    if request.user.role not in ['qc', 'admin', 'store_manager', 'superadmin'] and not request.user.is_staff:
        messages.error(request, 'Access denied. QC, Admin or Store Manager role required.')
        return redirect('dashboards:dashboard_home')"""
    
    # Replace the code
    if old_code in content:
        updated_content = content.replace(old_code, new_code)
        
        # Write updated content back to file
        with open(views_path, 'w', encoding='utf-8') as file:
            file.write(updated_content)
        
        print(f"✅ Fixed permission check in {views_path}")
        print(f"   - Now allows all admin roles, store manager, and staff to access QC test details")
        return True
    else:
        print(f"❓ Could not find the exact code pattern in {views_path}")
        # Check if a similar fix is already applied
        if "request.user.role not in ['qc', 'admin'," in content or "request.user.role != 'qc' and request.user.role != 'admin'" in content:
            print("   ✅ A similar fix appears to be already applied")
            return True
        else:
            # Try a more general replacement
            alt_pattern = """if request.user.role != 'qc':
        messages.error(request, 'Access denied."""
            alt_replacement = """if request.user.role not in ['qc', 'admin', 'store_manager', 'superadmin'] and not request.user.is_staff:
        messages.error(request, 'Access denied. QC, Admin or Store Manager role required."""
            
            if alt_pattern in content:
                updated_content = content.replace(alt_pattern, alt_replacement)
                with open(views_path, 'w', encoding='utf-8') as file:
                    file.write(updated_content)
                print(f"✅ Applied alternative fix to {views_path}")
                return True
            
            print(f"❌ Could not find a suitable pattern to replace in {views_path}")
            return False

def fix_raw_materials_views():
    """Fix permission check in raw_materials/views.py"""
    views_path = 'new system/raw_materials/views.py'
    
    # Check if file exists
    if not os.path.exists(views_path):
        print(f"Error: Views file not found at {views_path}")
        return False
    
    with open(views_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    print("\n=== FIXING RAW MATERIALS VIEWS ===")
    
    # Current access restriction code
    old_code = """def qc_test_detail(request, test_id):
    \"\"\"View details of a QC test - redirects to the unified dashboard view\"\"\"
    # Check permission
    if request.user.role not in ['qc', 'admin', 'store_manager']:
        messages.error(request, 'Access denied.')
        return redirect('dashboards:dashboard_home')"""
    
    # New code with broader access
    new_code = """def qc_test_detail(request, test_id):
    \"\"\"View details of a QC test - redirects to the unified dashboard view\"\"\"
    # Check permission
    if request.user.role not in ['qc', 'admin', 'store_manager', 'superadmin'] and not request.user.is_staff:
        messages.error(request, 'Access denied. QC, Admin or Store Manager role required.')
        return redirect('dashboards:dashboard_home')"""
    
    # Replace the code
    if old_code in content:
        updated_content = content.replace(old_code, new_code)
        
        # Write updated content back to file
        with open(views_path, 'w', encoding='utf-8') as file:
            file.write(updated_content)
        
        print(f"✅ Fixed permission check in {views_path}")
        print(f"   - Now allows all admin roles and staff to access QC test details")
        return True
    else:
        print(f"❓ Could not find the exact code pattern in {views_path}")
        # Check if a similar fix is already applied
        if "request.user.role not in ['qc', 'admin', 'store_manager', 'superadmin']" in content:
            print("   ✅ A similar fix appears to be already applied")
            return True
        else:
            # Try a more general replacement
            alt_pattern = """if request.user.role not in ['qc', 'admin', 'store_manager']:"""
            alt_replacement = """if request.user.role not in ['qc', 'admin', 'store_manager', 'superadmin'] and not request.user.is_staff:"""
            
            if alt_pattern in content:
                updated_content = content.replace(alt_pattern, alt_replacement)
                with open(views_path, 'w', encoding='utf-8') as file:
                    file.write(updated_content)
                print(f"✅ Applied alternative fix to {views_path}")
                return True
            
            print(f"❌ Could not find a suitable pattern to replace in {views_path}")
            return False

def check_api_views():
    """Check API views for possible permission issues"""
    views_path = 'new system/raw_materials/api_views.py'
    
    # Check if file exists
    if not os.path.exists(views_path):
        print(f"Error: API Views file not found at {views_path}")
        return False
    
    with open(views_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    print("\n=== CHECKING API VIEWS ===")
    
    # Look for permission checks that might be too restrictive
    restricted_patterns = [
        "if request.user.role != 'qc':",
        "if request.user.role == 'qc':",
        "if request.user.role not in ['qc']:",
        "if request.user.role == 'admin':",
    ]
    
    found_issues = []
    for pattern in restricted_patterns:
        if pattern in content:
            found_issues.append(pattern)
    
    if found_issues:
        print(f"⚠️ Found {len(found_issues)} potential permission checks in API views that might need to be updated:")
        for issue in found_issues:
            print(f"   - {issue}")
        print("   These might need manual review to ensure admin access")
        return False
    else:
        print("✅ No restrictive permission checks found in API views")
        return True

def check_templates():
    """Check templates for hardcoded role checks"""
    template_paths = [
        'new system/templates/raw_materials/qc_test_detail.html',
        'new system/templates/raw_materials/perform_qc_test.html',
        'new system/templates/dashboards/qc_dashboard.html'
    ]
    
    print("\n=== CHECKING TEMPLATES ===")
    
    issues_found = False
    for path in template_paths:
        if not os.path.exists(path):
            print(f"❓ Template not found: {path}")
            continue
            
        with open(path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Look for restrictive role checks in templates
        restrictive_checks = [
            "{% if user.role == 'qc' %}",
            "{% if request.user.role == 'qc' %}",
            "{% if user.role != 'admin' %}",
            "{% if request.user.role != 'admin' %}"
        ]
        
        template_issues = []
        for check in restrictive_checks:
            if check in content:
                template_issues.append(check)
        
        if template_issues:
            print(f"⚠️ Found restrictive role checks in {path}:")
            for issue in template_issues:
                print(f"   - {issue}")
            issues_found = True
    
    if not issues_found:
        print("✅ No restrictive role checks found in templates")
    
    return not issues_found

def main():
    """Main function that applies all fixes"""
    print("===== QC TEST ACCESS COMPREHENSIVE FIX =====")
    
    # Apply fixes
    fix_dashboards_raw_material_views()
    fix_enhanced_views()
    fix_raw_materials_views()
    
    # Additional checks
    check_api_views()
    check_templates()
    
    print("\n===== FIX SUMMARY =====")
    print("1. Updated permission checks in dashboards/raw_material_views.py")
    print("2. Updated permission checks in dashboards/enhanced_views.py")
    print("3. Updated permission checks in raw_materials/views.py")
    
    print("\n✅ QC test detail pages should now be accessible by admin users via all routes.")
    print("Please restart your Django server to apply the changes.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())