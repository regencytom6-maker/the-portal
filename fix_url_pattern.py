"""
Fix NoReverseMatch error for api_save_qc_test URL pattern.
This script addresses the URL reference issue in the QC dashboard.
"""

import os
import sys
import django
from pathlib import Path

# Set up Django environment
sys.path.append('new system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

def check_urls_configuration():
    """Check URL patterns for raw_materials app to find the API endpoint"""
    from django.urls import get_resolver, URLPattern, URLResolver
    
    resolver = get_resolver()
    print("\n=== CHECKING URL PATTERNS ===")
    
    # Check all URL patterns
    found_api_endpoints = []
    
    def extract_patterns_from_resolver(resolver, namespace=''):
        patterns = []
        for pattern in resolver.url_patterns:
            if isinstance(pattern, URLPattern):
                # This is a URL pattern with a view
                name = pattern.name
                if name and namespace:
                    full_name = f"{namespace}:{name}"
                else:
                    full_name = name or '(unnamed)'
                
                if name and ('api' in name or 'save' in name or 'qc' in name):
                    patterns.append((namespace, name))
                    print(f"  - {full_name}")
            
            elif isinstance(pattern, URLResolver):
                # This is a URL resolver (includes other patterns)
                new_namespace = pattern.namespace or namespace
                if new_namespace and namespace and new_namespace != namespace:
                    new_namespace = f"{namespace}:{new_namespace}"
                
                if new_namespace and ('api' in new_namespace or 'raw_materials' in new_namespace):
                    print(f"\nNamespace: {new_namespace}")
                
                patterns.extend(extract_patterns_from_resolver(pattern, new_namespace))
        
        return patterns
    
    found_api_endpoints = extract_patterns_from_resolver(resolver)
    
    # Special check for raw_materials namespace
    raw_materials_patterns = []
    for pattern in found_api_endpoints:
        if pattern[0] == 'raw_materials':
            raw_materials_patterns.append(pattern[1])
    
    if raw_materials_patterns:
        print(f"\nAll patterns in raw_materials namespace:")
        for pattern_name in raw_materials_patterns:
            print(f"  - {pattern_name}")
    
    return found_api_endpoints

def fix_qc_dashboard_template():
    """Fix the QC dashboard template URL reference"""
    template_path = Path("new system/templates/dashboards/qc_dashboard.html")
    
    if not template_path.exists():
        print(f"Error: Template file not found at {template_path}")
        return False
    
    with open(template_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    print("\n=== FIXING QC DASHBOARD TEMPLATE ===")
    
    # Find the problematic URL reference
    old_url = "{% url 'raw_materials:api_save_qc_test' %}"
    
    # Look for line 1692 specifically based on the error message
    lines = content.split('\n')
    line_number = 1691  # Line 1692 in 1-indexed form, 1691 in 0-indexed
    if line_number < len(lines):
        line = lines[line_number]
        print(f"Line 1692: {line}")
    
    # Possible fixes based on what we find in the URL patterns
    possible_replacements = [
        "{% url 'raw_materials:save_qc_test' %}",
        "{% url 'api:save_qc_test' %}",
        "{% url 'raw_materials:save_qc_results' %}",
    ]
    
    # First check if the problematic URL exists in the file
    if old_url not in content:
        print(f"Warning: Could not find '{old_url}' in the template.")
        
        # Try to find any URL pattern that looks like it might be the QC test API
        for line in content.split('\n'):
            if 'url' in line and 'qc' in line.lower() and 'test' in line.lower() and 'save' in line.lower():
                print(f"Found potential problematic URL: {line.strip()}")
                # This could be the problematic line
                if '{% url' in line and 'api_save_qc_test' in line:
                    old_url = line.strip()
        
        if old_url == "{% url 'raw_materials:api_save_qc_test' %}":
            print("Could not find the problematic URL reference.")
            return False
    
    # Check raw_materials app URLs
    print("Checking raw_materials URLs for save_qc_test endpoint...")
    raw_materials_urls_path = Path("new system/raw_materials/urls.py")
    
    if raw_materials_urls_path.exists():
        with open(raw_materials_urls_path, 'r', encoding='utf-8') as file:
            raw_materials_urls_content = file.read()
            print("Found raw_materials/urls.py. Looking for API endpoint pattern names...")
            
            # Check for patterns that match what we're looking for
            for line in raw_materials_urls_content.split('\n'):
                if 'path' in line and ('save_qc' in line or 'api_save_qc' in line):
                    print(f"  Found potential URL pattern: {line.strip()}")
    
    # Find the correct URL pattern from available ones
    found_endpoints = check_urls_configuration()
    correct_replacement = None
    
    if found_endpoints:
        print("\nPossible URL patterns to use:")
        for i, (namespace, pattern) in enumerate(found_endpoints):
            print(f"{i+1}. '{namespace}:{pattern}'")
            
        # Try to determine the best match
        for namespace, pattern in found_endpoints:
            if ('save_qc' in pattern and 'test' in pattern) or ('save' in pattern and 'qc' in pattern):
                correct_replacement = f"{{% url '{namespace}:{pattern}' %}}"
                print(f"\nSelected best match: {correct_replacement}")
                break
    
    if not correct_replacement:
        # If we couldn't determine the correct URL, try each possible replacement
        for replacement in possible_replacements:
            correct_replacement = replacement
            print(f"Trying replacement: {replacement}")
            break
    
    # Apply the fix
    if correct_replacement:
        # Find the exact line and context to update
        for i, line in enumerate(lines):
            if old_url in line or ('url' in line and 'api_save_qc_test' in line):
                print(f"Found line to update: {line}")
                lines[i] = line.replace(old_url, correct_replacement)
                
                # If this is not the same as old_url, it means we're replacing a different URL pattern
                if old_url not in line:
                    print(f"Replacing in line: {line}")
                    # Extract the URL pattern from the line
                    import re
                    url_pattern = re.search(r'{% url [\'"]raw_materials:api_save_qc_test[\'"] %}', line)
                    if url_pattern:
                        old_url_in_line = url_pattern.group(0)
                        lines[i] = line.replace(old_url_in_line, correct_replacement)
                        print(f"Replaced: {old_url_in_line}")
                        print(f"With: {correct_replacement}")
                    else:
                        print(f"Could not extract URL pattern from line: {line}")
        
        updated_content = '\n'.join(lines)
        
        with open(template_path, 'w', encoding='utf-8') as file:
            file.write(updated_content)
        
        print(f"\n✅ Fixed URL reference in {template_path}")
        print(f"   Changed: {old_url}")
        print(f"   To:      {correct_replacement}")
        return True
    else:
        print("\n❌ Could not determine the correct URL pattern to use.")
        return False

def add_missing_url_pattern():
    """Add the missing URL pattern to raw_materials/urls.py"""
    urls_path = Path("new system/raw_materials/urls.py")
    
    if not urls_path.exists():
        print(f"Error: URLs file not found at {urls_path}")
        return False
    
    with open(urls_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Check if api_save_qc_test already exists
    if "api_save_qc_test" in content:
        print("\nURL pattern 'api_save_qc_test' already exists but may not be properly defined.")
        return False
    
    # Look for a save_qc_test or similar pattern
    existing_patterns = []
    for line in content.split('\n'):
        if 'path(' in line and ('save_qc' in line or 'qc_test' in line):
            existing_patterns.append(line.strip())
    
    if existing_patterns:
        print("\nFound existing patterns that might be related:")
        for pattern in existing_patterns:
            print(f"  {pattern}")
        
        # Check if we can identify a pattern to use as a base for our new pattern
        for i, line in enumerate(content.split('\n')):
            if 'path(' in line and 'save_qc' in line and 'name=' in line:
                # Extract the view function
                view_function = None
                parts = line.split(',')
                for part in parts:
                    if 'views.' in part or '.' not in part and 'path' not in part and 'name' not in part:
                        view_function = part.strip()
                        break
                
                if not view_function:
                    continue
                
                print(f"Found view function: {view_function}")
                
                # Add new pattern at the end of the urlpatterns list
                lines = content.split('\n')
                
                # Find where urlpatterns ends
                for j in range(len(lines) - 1, 0, -1):
                    if ']' in lines[j] and 'urlpatterns' in content[:j]:
                        # Insert the new pattern just before the closing bracket
                        new_pattern = f"    path('api/save-qc-test/', {view_function}, name='api_save_qc_test'),"
                        lines.insert(j, new_pattern)
                        break
                
                updated_content = '\n'.join(lines)
                
                with open(urls_path, 'w', encoding='utf-8') as file:
                    file.write(updated_content)
                
                print("✅ Added api_save_qc_test URL pattern")
                return True
    
    print("\nCould not find a suitable pattern to use as a base. Manual fix required.")
    return False

def main():
    """Main function to execute all fixes"""
    print("Starting fix for NoReverseMatch error...")
    
    # First, check URLs configuration
    found_endpoints = check_urls_configuration()
    
    # Now let's just directly fix the template with the correct URL
    template_path = Path("new system/templates/dashboards/qc_dashboard.html")
    
    if not template_path.exists():
        print(f"Error: Template file not found at {template_path}")
        return 1
    
    print("\n=== FIXING QC DASHBOARD TEMPLATE ===")
    
    with open(template_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Find the problematic line (line 1692)
    old_url = "{% url 'raw_materials:api_save_qc_test' %}"
    new_url = "{% url 'raw_materials:save_qc_test' %}"  # This is the correct URL based on our findings
    
    # Try to find the line number 1692 (1691 in 0-indexed)
    lines = content.split('\n')
    if len(lines) >= 1692:
        problematic_line = lines[1691]
        print(f"Line 1692: {problematic_line}")
        
        # Check if this is indeed the problematic line
        if "url:" in problematic_line and "api_save_qc_test" in problematic_line:
            # Double check for quote style
            if '"raw_materials:api_save_qc_test"' in problematic_line:
                fixed_line = problematic_line.replace('"raw_materials:api_save_qc_test"', '"raw_materials:save_qc_test"')
            else:
                fixed_line = problematic_line.replace("'raw_materials:api_save_qc_test'", "'raw_materials:save_qc_test'")
            
            # Make sure we actually made a change
            if fixed_line != problematic_line:
                lines[1691] = fixed_line
                updated_content = '\n'.join(lines)
                
                with open(template_path, 'w', encoding='utf-8') as file:
                    file.write(updated_content)
                
                print("\n✅ Fixed URL reference in specific line 1692")
                print(f"   Changed: {problematic_line}")
                print(f"   To:      {fixed_line}")
                return 0
            else:
                print("\nWarning: Failed to replace the URL pattern in line 1692.")
        else:
            print("\nWarning: Line 1692 does not contain the expected URL pattern.")
    
    # If the line-specific approach didn't work, let's try a more general approach
    # Try to replace any occurrence of api_save_qc_test with save_qc_test
    if "raw_materials:api_save_qc_test" in content:
        updated_content = content.replace("raw_materials:api_save_qc_test", "raw_materials:save_qc_test")
        
        # Only write if changes were made
        if updated_content != content:
            with open(template_path, 'w', encoding='utf-8') as file:
                file.write(updated_content)
            
            print(f"\n✅ Fixed URL reference in {template_path} using general replacement")
            print(f"   Changed: raw_materials:api_save_qc_test")
            print(f"   To:      raw_materials:save_qc_test")
            return 0
    
    # Last resort: add the missing URL pattern to raw_materials/urls.py
    print("\n⚠️ Could not fix the template. Trying to add the missing URL pattern...")
    urls_path = Path("new system/raw_materials/urls.py")
    
    if urls_path.exists():
        with open(urls_path, 'r', encoding='utf-8') as file:
            urls_content = file.read()
        
        # Check if api_save_qc_test already exists
        if "'api_save_qc_test'" in urls_content or '"api_save_qc_test"' in urls_content:
            print("URL pattern 'api_save_qc_test' already exists but may be misconfigured.")
        else:
            # Find the save_qc_test pattern to create an alias
            lines = urls_content.split('\n')
            for i, line in enumerate(lines):
                if 'path(' in line and "'save_qc_test'" in line:
                    # Create a new pattern with the same view function but different name
                    # Extract the view function
                    view_function = None
                    parts = line.split(',')
                    for part in parts:
                        if 'views.' in part or 'api_views.' in part:
                            view_function = part.strip()
                            break
                    
                    if view_function:
                        # Add a new pattern just after the existing one
                        new_pattern = line.replace("'save_qc_test'", "'api_save_qc_test'")
                        lines.insert(i + 1, new_pattern)
                        
                        with open(urls_path, 'w', encoding='utf-8') as file:
                            file.write('\n'.join(lines))
                        
                        print("✅ Added api_save_qc_test URL pattern as alias to save_qc_test")
                        return 0
    
    # If we reach here, we couldn't fix the issue
    print("\n❗ Could not automatically fix the issue.")
    print("Please check the URL configuration manually and update the template accordingly.")
    print("\nManual fix options:")
    print("1. Change line 1692 in qc_dashboard.html to use 'raw_materials:save_qc_test' instead of 'raw_materials:api_save_qc_test'")
    print("2. Add 'api_save_qc_test' URL pattern as an alias to raw_materials/urls.py")
    
    return 1

if __name__ == "__main__":
    sys.exit(main())