"""
Verify QC Dashboard Button Fix
This script checks the template files to ensure completeTest is properly defined
"""
import os

def verify_qc_button_fix():
    print("\n=== QC Dashboard Button Fix Verification ===")
    
    # Path to qc_dashboard.html
    qc_dashboard_path = os.path.join(
        "new system", "templates", "dashboards", "qc_dashboard.html"
    )
    
    if not os.path.exists(qc_dashboard_path):
        print(f"❌ Template file not found at expected path: {qc_dashboard_path}")
        return
    
    # Read template content
    with open(qc_dashboard_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check for function definition
    if "function completeTest(phaseId, bmrNumber, result)" in content:
        print("✅ completeTest function is properly defined")
    else:
        print("❌ completeTest function is not properly defined")
    
    # Check for button implementation
    button_pattern = 'onclick="completeTest('
    button_count = content.count(button_pattern)
    
    if button_count > 0:
        print(f"✅ Found {button_count} buttons using completeTest function")
    else:
        print("❌ No buttons found using completeTest function")
    
    # Check if buttons using wrong function name
    wrong_button = 'onclick="handleCompleteTest('
    wrong_count = content.count(wrong_button)
    
    if wrong_count > 0:
        print(f"❌ Found {wrong_count} buttons still using handleCompleteTest function")
    else:
        print("✅ No buttons using incorrect handleCompleteTest function")
    
    # Check form submission fields
    if "'action': action," in content and "'phase_id': phaseId," in content:
        print("✅ Form submission fields properly configured")
    else:
        print("❌ Form submission fields may be incorrect")
    
    print("\n=== Verification Complete ===")
    print("Please refresh the page and test the Pass/Fail buttons.")

if __name__ == "__main__":
    verify_qc_button_fix()