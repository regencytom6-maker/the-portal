"""
Apply comprehensive QC test completion fix across the entire codebase.
This script ensures that all QC test forms correctly set the status field.
"""

import os
import sys
import re
from pathlib import Path

# Constants
QC_DASHBOARD_PATH = Path('new system/templates/dashboards/qc_dashboard.html')
QC_DASHBOARD_FIXED_PATH = Path('new system/templates/dashboards/qc_dashboard_fixed.html')
QC_MODAL_PATH = Path('new system/templates/dashboards/qc_test_modal.html')

# Helper function to update all QC dashboard files
def fix_qc_dashboard_files():
    """Fix all QC dashboard files to properly set status on direct submit"""
    
    # List of all dashboard files to check
    dashboard_files = [
        QC_DASHBOARD_PATH,
        QC_DASHBOARD_FIXED_PATH,
        QC_MODAL_PATH,
    ]
    
    # Additional files discovered during search
    for root, dirs, files in os.walk(Path('new system/templates')):
        for file in files:
            if file.endswith('.html') and 'qc' in file.lower() and 'dashboard' in file.lower():
                file_path = Path(root) / file
                if file_path not in dashboard_files:
                    dashboard_files.append(file_path)
    
    fixed_count = 0
    
    for file_path in dashboard_files:
        if not file_path.exists():
            print(f"Skipping non-existent file: {file_path}")
            continue
            
        # Read content
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Look for direct submit button definition
        direct_submit_pattern = r'<button[^>]*id="directSubmitBtn"[^>]*>.*?</button>'
        direct_submit_match = re.search(direct_submit_pattern, content)
        
        # Look for existing click handler
        click_handler_pattern = r'\$\(["\']\#directSubmitBtn["\']\)\.click\(function\('
        click_handler_exists = re.search(click_handler_pattern, content)
        
        if direct_submit_match and not click_handler_exists:
            # Insert the click handler right before the </script> tag
            script_end_pos = content.rfind('</script>')
            
            if script_end_pos != -1:
                click_handler = """
    // Direct submit button handler - ensures status is set to 'approved'
    $("#directSubmitBtn").click(function(e) {
        e.preventDefault();
        
        // Get form data
        var formData = $('#qcTestForm').serializeArray();
        
        // Convert to object for easier manipulation
        var formObject = {};
        $.each(formData, function(i, field) {
            formObject[field.name] = field.value;
        });
        
        // Set status to approved directly
        formObject['status'] = 'approved';
        
        // Log the data being submitted
        console.log("Direct submitting data with approved status:", formObject);
        
        // Disable button and show loading state
        $(this).prop('disabled', true).html('<span class="spinner-border spinner-border-sm"></span> Processing...');
        
        // Make the AJAX request
        $.ajax({
            url: '{% url "raw_materials:api_save_qc_test" %}',
            type: "POST",
            data: formObject,
            success: function(response) {
                console.log("Direct submit success response:", response);
                
                if (response.success) {
                    // Close the modal
                    $('#qcTestingModal').modal('hide');
                    
                    // Show success message
                    alert('QC test completed successfully! The batch has been approved.');
                    
                    // Reload the page to show updated data
                    location.reload();
                } else {
                    // Show error message
                    alert('Error: ' + (response.error || 'Unknown error'));
                    $("#directSubmitBtn").prop('disabled', false).html('Complete & Approve');
                }
            },
            error: function(xhr, status, error) {
                console.error("Error completing QC test:", error);
                alert('Error: ' + error);
                $("#directSubmitBtn").prop('disabled', false).html('Complete & Approve');
            }
        });
    });
"""
                # Insert the handler before the end of script tag
                new_content = content[:script_end_pos] + click_handler + content[script_end_pos:]
                
                # Update the button text for clarity
                new_content = re.sub(
                    r'<button([^>]*)id="directSubmitBtn"([^>]*)>.*?</button>',
                    r'<button\1id="directSubmitBtn"\2>Complete & Approve</button>',
                    new_content
                )
                
                # Save updated content
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(new_content)
                
                print(f"✅ Added direct submit handler to: {file_path}")
                fixed_count += 1
            else:
                print(f"⚠️ Could not find script end tag in: {file_path}")
        elif not direct_submit_match:
            print(f"ℹ️ No direct submit button found in: {file_path}")
        else:
            print(f"ℹ️ Click handler already exists in: {file_path}")
    
    return fixed_count

# Create the QC completion verification utility
def create_qc_verification_utility():
    """Create a utility script to verify QC test completion synchronization"""
    
    verify_script_path = Path('verify_qc_completion.py')
    
    verify_script_content = """\"\"\"
QC Test Completion Verification Utility

This script checks for mismatches between QC test statuses and their material batch statuses.
It helps verify that QC test completion is working correctly.
\"\"\"

import os
import sys
import django
import logging
from datetime import datetime

# Set up Django environment
sys.path.append('new system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'manufacturing_system.settings')
django.setup()

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Import models after Django setup
from raw_materials.models import MaterialBatch, QCTest

def check_qc_test_batch_sync():
    \"\"\"Check for synchronization issues between QC tests and material batches\"\"\"
    
    # Get all approved QC tests
    approved_tests = QCTest.objects.filter(status='approved')
    logger.info(f"Found {approved_tests.count()} approved QC tests")
    
    # Check if their batches are also approved
    mismatches = []
    for test in approved_tests:
        if test.material_batch.status != 'approved':
            mismatches.append({
                'test_id': test.id,
                'test_status': test.status,
                'batch_id': test.material_batch.id,
                'batch_number': test.material_batch.batch_number,
                'batch_status': test.material_batch.status
            })
    
    # Get all rejected QC tests
    rejected_tests = QCTest.objects.filter(status='rejected')
    logger.info(f"Found {rejected_tests.count()} rejected QC tests")
    
    # Check if their batches are also rejected
    for test in rejected_tests:
        if test.material_batch.status != 'rejected':
            mismatches.append({
                'test_id': test.id,
                'test_status': test.status,
                'batch_id': test.material_batch.id,
                'batch_number': test.material_batch.batch_number,
                'batch_status': test.material_batch.status
            })
    
    # Report results
    if mismatches:
        logger.warning(f"Found {len(mismatches)} QC tests with status mismatch!")
        print("\\n===== QC TEST STATUS MISMATCHES =====")
        print(f"Found {len(mismatches)} QC tests where status doesn't match batch status:")
        for i, mismatch in enumerate(mismatches, 1):
            print(f"{i}. Test #{mismatch['test_id']} status: {mismatch['test_status']} but " +
                  f"Batch #{mismatch['batch_id']} ({mismatch['batch_number']}) status: {mismatch['batch_status']}")
        print("\\nThese tests need to be fixed to ensure proper synchronization.")
    else:
        logger.info("All QC tests and batches are properly synchronized!")
        print("\\n✅ All QC tests and batches are properly synchronized!")
    
    return mismatches

def fix_mismatched_tests(auto_fix=False):
    \"\"\"Fix mismatched tests by updating batch status to match test status\"\"\"
    
    mismatches = check_qc_test_batch_sync()
    
    if not mismatches:
        return
        
    if auto_fix:
        print("\\n===== APPLYING AUTOMATIC FIXES =====")
        fixed_count = 0
        
        for mismatch in mismatches:
            test_id = mismatch['test_id']
            test = QCTest.objects.get(id=test_id)
            batch = test.material_batch
            
            # Update batch status to match test status
            old_status = batch.status
            batch.status = test.status
            
            # Update additional fields based on status
            if test.status == 'approved':
                if not batch.approved_date:
                    batch.approved_date = datetime.now()
                if not batch.approved_by and test.completed_by:
                    batch.approved_by = test.completed_by
            elif test.status == 'rejected':
                if not batch.rejection_date:
                    batch.rejection_date = datetime.now()
                if not batch.rejected_by and test.completed_by:
                    batch.rejected_by = test.completed_by
                    
            # Save the changes
            batch.save()
            fixed_count += 1
            
            print(f"Fixed Batch #{batch.id} ({batch.batch_number}): {old_status} → {batch.status}")
            
        print(f"\\n✅ Fixed {fixed_count} mismatched tests")
    else:
        print("\\nTo automatically fix these mismatches, run this script with the --fix option:")
        print("    python verify_qc_completion.py --fix")

def main():
    \"\"\"Main function\"\"\"
    print("===== QC TEST COMPLETION VERIFICATION UTILITY =====")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check if auto-fix option is enabled
    auto_fix = '--fix' in sys.argv
    
    # Check and potentially fix mismatches
    fix_mismatched_tests(auto_fix)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
"""
    
    # Create the verification script file
    with open(verify_script_path, 'w', encoding='utf-8') as file:
        file.write(verify_script_content)
        
    print(f"✅ Created QC test completion verification utility: {verify_script_path}")
    
    return True

def main():
    """Main function to apply all fixes"""
    print("Starting comprehensive QC completion fix across the codebase...")
    
    # 1. Fix QC dashboard files
    fixed_count = fix_qc_dashboard_files()
    
    # 2. Create verification utility
    create_qc_verification_utility()
    
    print("\nQC completion fix applied successfully!")
    print(f"Updated {fixed_count} dashboard files to properly handle QC test completion")
    print("\nTo verify and fix existing records:")
    print("1. Run the verification utility: python verify_qc_completion.py")
    print("2. To automatically fix mismatches: python verify_qc_completion.py --fix")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())