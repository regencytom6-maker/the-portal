/**
 * Direct QC function fix script
 * This script will directly override the onclick attributes of the QC buttons
 * to use a simplified function that doesn't rely on the global completeTest function
 */

document.addEventListener('DOMContentLoaded', function() {
    console.log("QC Button fix script running");
    
    // Find all QC pass and fail buttons
    const passButtons = document.querySelectorAll('.btn-success[onclick*="completeTest"]');
    const failButtons = document.querySelectorAll('.btn-danger[onclick*="completeTest"]');
    
    console.log(`Found ${passButtons.length} pass buttons and ${failButtons.length} fail buttons`);
    
    // Direct handle function that doesn't rely on completeTest
    function directHandle(phaseId, bmrNumber, result) {
        console.log("Direct handle called with:", phaseId, bmrNumber, result);
        const action = result === 'approve' ? 'pass' : 'fail';
        const actionText = result === 'approve' ? 'approving' : 'rejecting';
        const notes = prompt(`Enter notes for ${actionText} QC test for BMR ${bmrNumber}:`);
        
        if (notes !== null) {
            // Create a form element
            const form = document.createElement('form');
            form.method = 'POST';
            form.action = '/dashboard/qc/';
            
            // Add CSRF token if available
            const csrfTokenElement = document.querySelector('[name=csrfmiddlewaretoken]');
            if (csrfTokenElement) {
                form.appendChild(csrfTokenElement.cloneNode());
            }
            
            // Add form data
            const fields = {
                'phase_id': phaseId,
                'action': action,
                'test_results': notes
            };
            
            for (const [key, value] of Object.entries(fields)) {
                const input = document.createElement('input');
                input.type = 'hidden';
                input.name = key;
                input.value = value;
                form.appendChild(input);
            }
            
            document.body.appendChild(form);
            form.submit();
        }
    }
    
    // Replace onclick handlers for pass buttons
    passButtons.forEach(function(button) {
        const onclickAttr = button.getAttribute('onclick');
        const match = onclickAttr.match(/completeTest\('([^']+)', '([^']+)', 'approve'\)/);
        
        if (match && match.length >= 3) {
            const phaseId = match[1];
            const bmrNumber = match[2];
            
            // Replace the onclick handler
            button.onclick = function(event) {
                event.preventDefault();
                directHandle(phaseId, bmrNumber, 'approve');
            };
            console.log(`Fixed pass button for phase ${phaseId}, bmr ${bmrNumber}`);
        }
    });
    
    // Replace onclick handlers for fail buttons
    failButtons.forEach(function(button) {
        const onclickAttr = button.getAttribute('onclick');
        const match = onclickAttr.match(/completeTest\('([^']+)', '([^']+)', 'reject'\)/);
        
        if (match && match.length >= 3) {
            const phaseId = match[1];
            const bmrNumber = match[2];
            
            // Replace the onclick handler
            button.onclick = function(event) {
                event.preventDefault();
                directHandle(phaseId, bmrNumber, 'reject');
            };
            console.log(`Fixed fail button for phase ${phaseId}, bmr ${bmrNumber}`);
        }
    });
    
    console.log("QC Button fix script complete");
});