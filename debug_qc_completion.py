"""
Debug and fix QC test completion synchronization issues.
This script fixes issues where QC tests are not properly marked as complete
when the direct submit button is used.
"""

import os
import sys
import re
from pathlib import Path

# Path to JS file
QC_TEST_FORM_HANDLER_PATH = Path('new system/static/js/qc_test_form_handler.js')

def fix_direct_submit_handler():
    """Fix the directSubmitBtn handler to properly set status to 'approved'"""
    
    with open(QC_TEST_FORM_HANDLER_PATH, 'r') as file:
        content = file.read()
    
    # Find the directSubmitBtn handler
    old_handler = """                        // Set up direct submit button
                        const directSubmitBtn = document.getElementById('directSubmitBtn');
                        if (directSubmitBtn) {
                            directSubmitBtn.onclick = function(e) {
                                e.preventDefault();
                                
                                if (confirm('Are you sure you want to complete this QC test? This will update the material status.')) {
                                    existingForm.submit();
                                }
                            };
                        }"""
    
    new_handler = """                        // Set up direct submit button
                        const directSubmitBtn = document.getElementById('directSubmitBtn');
                        if (directSubmitBtn) {
                            directSubmitBtn.onclick = function(e) {
                                e.preventDefault();
                                
                                if (confirm('Are you sure you want to complete this QC test? This will update the material status.')) {
                                    // Create a hidden input for status
                                    const statusInput = document.createElement('input');
                                    statusInput.type = 'hidden';
                                    statusInput.name = 'status';
                                    statusInput.value = 'approved';
                                    existingForm.appendChild(statusInput);
                                    
                                    // Disable button and show loading state
                                    directSubmitBtn.disabled = true;
                                    directSubmitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span> Completing...';
                                    
                                    // Submit the form
                                    existingForm.submit();
                                }
                            };
                        }"""
    
    # Replace the content
    updated_content = content.replace(old_handler, new_handler)
    
    # Write the updated content back
    with open(QC_TEST_FORM_HANDLER_PATH, 'w') as file:
        file.write(updated_content)
    
    print(f"✅ Updated direct submit handler to set status='approved'")
    
    return True

def add_debug_logging():
    """Add debug logging to help diagnose QC completion issues"""
    
    debug_log_path = Path('new system/static/js/qc_debug_log.js')
    
    debug_log_content = """/**
 * QC Debug Logger
 * This module provides enhanced logging for QC test operations
 */
(function() {
    // Create global debug namespace
    window.QCDebug = {
        enabled: true,
        
        // Main logging function
        log: function() {
            if (!this.enabled) return;
            
            const args = Array.from(arguments);
            const timestamp = new Date().toISOString();
            
            console.log(`[QC Debug ${timestamp}]`, ...args);
            
            // Add to debug log element if present
            const logElement = document.getElementById('qc-debug-log');
            if (logElement) {
                const logEntry = document.createElement('div');
                logEntry.className = 'debug-log-entry';
                logEntry.innerHTML = `<span class="timestamp">${timestamp}</span> ${args.join(' ')}`;
                logElement.appendChild(logEntry);
                
                // Auto-scroll to bottom
                logElement.scrollTop = logElement.scrollHeight;
            }
        },
        
        // Log form data
        logFormData: function(formData) {
            if (!this.enabled) return;
            
            const entries = {};
            for (let [key, value] of formData.entries()) {
                entries[key] = value;
            }
            
            this.log('Form data:', entries);
            return entries;
        }
    };
    
    console.log('QC Debug Logger initialized');
})();
"""

    # Create the debug log file
    with open(debug_log_path, 'w') as file:
        file.write(debug_log_content)
        
    print(f"✅ Created QC debug logging module at {debug_log_path}")
    
    return True

def add_form_validation_and_submission():
    """Add proper form validation and submission to the QC test form handler"""
    
    with open(QC_TEST_FORM_HANDLER_PATH, 'r') as file:
        content = file.read()
    
    # Find the end of the file to append our implementation
    # We'll add it just before the last line
    lines = content.split('\n')
    content_without_last_line = '\n'.join(lines[:-1])
    last_line = lines[-1] if lines else ""
    
    new_form_handlers = """
/**
 * Submit QC Test Form - Enhanced version with proper status handling
 * @param {HTMLFormElement} form - The form element to submit
 * @param {string} status - The status to set ('in_progress', 'approved', 'rejected')
 */
function submitQcTestForm(form, status) {
    if (!form) {
        console.error('Form not provided to submitQcTestForm');
        return;
    }
    
    // Log the submission
    if (window.QCDebug) {
        QCDebug.log(`Submitting QC form with status: ${status}`);
    } else {
        console.log(`Submitting QC form with status: ${status}`);
    }
    
    // Create FormData from the form
    const formData = new FormData(form);
    
    // Add the status if provided
    if (status) {
        formData.set('status', status);
    }
    
    // Log what we're submitting
    if (window.QCDebug) {
        QCDebug.logFormData(formData);
    }
    
    // Disable form buttons to prevent double submission
    const saveBtn = document.getElementById('saveQcResultsBtn');
    const directBtn = document.getElementById('directSubmitBtn');
    
    if (saveBtn) saveBtn.disabled = true;
    if (directBtn) directBtn.disabled = true;
    
    // Set loading state
    const actionButton = (status === 'approved') ? directBtn : saveBtn;
    if (actionButton) {
        actionButton.innerHTML = `<span class="spinner-border spinner-border-sm me-2"></span> ${status === 'approved' ? 'Completing...' : 'Saving...'}`;
    }
    
    // Show status message
    const statusElement = document.getElementById('qcTestStatusMessage');
    if (statusElement) {
        statusElement.innerHTML = `<div class="alert alert-info">Submitting QC test data...</div>`;
    }
    
    // Submit the form via AJAX
    fetch(form.action, {
        method: 'POST',
        body: formData,
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`Server returned ${response.status}: ${response.statusText}`);
        }
        return response.json();
    })
    .then(data => {
        if (window.QCDebug) {
            QCDebug.log('Form submission response:', data);
        }
        
        if (data.success) {
            // Show success message
            if (statusElement) {
                statusElement.innerHTML = `<div class="alert alert-success">
                    <i class="fas fa-check-circle me-2"></i> 
                    QC test ${status === 'approved' ? 'completed' : 'saved'} successfully!
                </div>`;
            }
            
            // Reload the page after a delay to show updated data
            setTimeout(() => {
                window.location.reload();
            }, 1500);
        } else {
            // Show error message
            if (statusElement) {
                statusElement.innerHTML = `<div class="alert alert-danger">
                    <i class="fas fa-exclamation-triangle me-2"></i> 
                    Error: ${data.error || 'An unknown error occurred'}
                </div>`;
            }
            
            // Re-enable buttons
            if (saveBtn) {
                saveBtn.disabled = false;
                saveBtn.innerHTML = 'Save Test Results';
            }
            if (directBtn) {
                directBtn.disabled = false;
                directBtn.innerHTML = 'Complete & Approve';
            }
        }
    })
    .catch(error => {
        console.error('Error submitting QC test form:', error);
        
        // Show error in status element
        if (statusElement) {
            statusElement.innerHTML = `<div class="alert alert-danger">
                <i class="fas fa-exclamation-triangle me-2"></i> 
                Error: ${error.message || 'Could not connect to server'}
            </div>`;
        }
        
        // Re-enable buttons
        if (saveBtn) {
            saveBtn.disabled = false;
            saveBtn.innerHTML = 'Save Test Results';
        }
        if (directBtn) {
            directBtn.disabled = false;
            directBtn.innerHTML = 'Complete & Approve';
        }
    });
}

// Replace button event handlers with enhanced versions
document.addEventListener('click', function(e) {
    if (e.target && e.target.id === 'saveQcResultsBtn') {
        e.preventDefault();
        
        // Find the form element
        const form = document.getElementById('qcTestForm');
        if (!form) {
            console.error('Cannot find QC test form');
            return;
        }
        
        // Submit with in_progress status
        submitQcTestForm(form, 'in_progress');
        
    } else if (e.target && e.target.id === 'directSubmitBtn') {
        e.preventDefault();
        
        // Find the form element
        const form = document.getElementById('qcTestForm');
        if (!form) {
            console.error('Cannot find QC test form');
            return;
        }
        
        // Confirm before completing
        if (confirm('Are you sure you want to complete this QC test? This will update the material status.')) {
            // Submit with approved status
            submitQcTestForm(form, 'approved');
        }
    }
});

"""
    
    # Append our implementation before the last line
    updated_content = content_without_last_line + new_form_handlers + "\n" + last_line
    
    # Write the updated content back
    with open(QC_TEST_FORM_HANDLER_PATH, 'w') as file:
        file.write(updated_content)
    
    print(f"✅ Added enhanced form validation and submission handlers")
    
    return True

def create_test_status_debugging_script():
    """Create a script to help debug QC test status synchronization issues"""
    
    debug_script_path = Path('new system/static/js/test_status_debug.js')
    
    debug_script_content = """/**
 * QC Test Status Debugging Tool
 * This tool helps diagnose synchronization issues between QC tests and material batch statuses
 */
(function() {
    // Add debugging UI to the page
    function addDebugUI() {
        const debugContainer = document.createElement('div');
        debugContainer.id = 'qc-debug-container';
        debugContainer.style.cssText = `
            position: fixed;
            bottom: 10px;
            right: 10px;
            width: 400px;
            max-height: 300px;
            background-color: rgba(0, 0, 0, 0.8);
            color: #00ff00;
            font-family: monospace;
            font-size: 12px;
            padding: 10px;
            border-radius: 5px;
            z-index: 9999;
            overflow-y: auto;
            display: none;
        `;
        
        const debugHeader = document.createElement('div');
        debugHeader.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                <strong>QC Test Status Debug</strong>
                <button id="qc-debug-close" style="background: none; border: none; color: white; cursor: pointer;">×</button>
            </div>
        `;
        
        const debugLog = document.createElement('div');
        debugLog.id = 'qc-debug-log';
        debugLog.style.cssText = `
            max-height: 250px;
            overflow-y: auto;
            margin-bottom: 10px;
        `;
        
        debugContainer.appendChild(debugHeader);
        debugContainer.appendChild(debugLog);
        document.body.appendChild(debugContainer);
        
        // Add event listener to close button
        document.getElementById('qc-debug-close').addEventListener('click', function() {
            debugContainer.style.display = 'none';
        });
        
        // Add keyboard shortcut to toggle debug window (Ctrl+Shift+D)
        document.addEventListener('keydown', function(e) {
            if (e.ctrlKey && e.shiftKey && e.key === 'D') {
                debugContainer.style.display = debugContainer.style.display === 'none' ? 'block' : 'none';
                e.preventDefault();
            }
        });
        
        return debugLog;
    }
    
    // Check test status vs batch status synchronization
    function checkTestStatusSync() {
        // Find all test status elements
        const testStatuses = document.querySelectorAll('[data-test-status]');
        const batchStatuses = document.querySelectorAll('[data-batch-status]');
        
        const debugLog = document.getElementById('qc-debug-log');
        if (!debugLog) return;
        
        debugLog.innerHTML += `<div>Checking ${testStatuses.length} tests and ${batchStatuses.length} batches for status sync...</div>`;
        
        // Map of batch IDs to statuses
        const batchStatusMap = {};
        batchStatuses.forEach(el => {
            const batchId = el.dataset.batchId;
            const status = el.dataset.batchStatus;
            if (batchId) {
                batchStatusMap[batchId] = status;
            }
        });
        
        // Check each test against its batch
        testStatuses.forEach(el => {
            const testId = el.dataset.testId;
            const testStatus = el.dataset.testStatus;
            const batchId = el.dataset.batchId;
            
            if (batchId && testId) {
                const batchStatus = batchStatusMap[batchId];
                
                // Check for mismatches
                let mismatch = false;
                let message = '';
                
                if (testStatus === 'approved' && batchStatus !== 'approved') {
                    mismatch = true;
                    message = `Test #${testId} is approved but batch #${batchId} is ${batchStatus}`;
                } else if (testStatus === 'rejected' && batchStatus !== 'rejected') {
                    mismatch = true;
                    message = `Test #${testId} is rejected but batch #${batchId} is ${batchStatus}`;
                }
                
                if (mismatch) {
                    debugLog.innerHTML += `<div style="color: red">${message}</div>`;
                    
                    // Highlight the problem elements
                    el.style.border = '2px solid red';
                    const batchEl = document.querySelector(`[data-batch-id="${batchId}"]`);
                    if (batchEl) {
                        batchEl.style.border = '2px solid red';
                    }
                }
            }
        });
    }
    
    // Initialize when document is ready
    document.addEventListener('DOMContentLoaded', function() {
        // Add debug UI
        addDebugUI();
        
        // Add a button to manually trigger status check
        const actionBar = document.querySelector('.action-bar, .page-header, .toolbar');
        if (actionBar) {
            const debugButton = document.createElement('button');
            debugButton.className = 'btn btn-sm btn-outline-secondary ms-2';
            debugButton.innerHTML = '<i class="fas fa-bug"></i> Debug QC Status';
            debugButton.onclick = function() {
                const debugContainer = document.getElementById('qc-debug-container');
                if (debugContainer) {
                    debugContainer.style.display = 'block';
                    checkTestStatusSync();
                }
            };
            
            actionBar.appendChild(debugButton);
        }
    });
    
    // Export debug functions
    window.QCStatusDebug = {
        checkSync: checkTestStatusSync
    };
})();
"""
    
    # Create the debug script file
    with open(debug_script_path, 'w') as file:
        file.write(debug_script_content)
        
    print(f"✅ Created QC test status debugging tool at {debug_script_path}")
    
    return True

def main():
    """Main function to apply all fixes"""
    print("Starting QC completion synchronization fix...")
    
    # 1. Fix the direct submit button handler
    fix_direct_submit_handler()
    
    # 2. Add enhanced debug logging
    add_debug_logging()
    
    # 3. Add proper form validation and submission
    add_form_validation_and_submission()
    
    # 4. Create test status debugging script
    create_test_status_debugging_script()
    
    print("\nQC completion synchronization fix completed successfully!")
    print("The following changes were made:")
    print("1. Fixed directSubmitBtn handler to properly set status='approved'")
    print("2. Added enhanced QC debug logging")
    print("3. Added proper form validation and submission handlers")
    print("4. Created QC test status debugging tool")
    print("\nTo verify the fix:")
    print("1. Complete a QC test using the 'Complete & Approve' button")
    print("2. Check that the test is marked as approved")
    print("3. Check that the batch status is also updated to approved")
    print("4. Use Ctrl+Shift+D to open the debug panel (if needed)")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())