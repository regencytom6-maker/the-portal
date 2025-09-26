// Test script for checking batch selection implementation

console.log('Starting batch selection test...');

// Check if batch selection modal exists
if ($('#batchSelectionModal').length) {
    console.log('✅ Batch selection modal found');
} else {
    console.log('❌ Batch selection modal not found');
}

// Check if batch detail modal exists
if ($('#batchDetailModal').length) {
    console.log('✅ Batch detail modal found');
} else {
    console.log('❌ Batch detail modal not found');
}

// Check if start-dispensing-btn elements have the correct attributes
const startButtons = $('.start-dispensing-btn');
console.log(`Found ${startButtons.length} start dispensing buttons`);

startButtons.each(function(index) {
    const $btn = $(this);
    console.log(`Button ${index + 1}:`);
    console.log(`  - Toggle: ${$btn.attr('data-bs-toggle')}`);
    console.log(`  - Target: ${$btn.attr('data-bs-target')}`);
    console.log(`  - BMR ID: ${$btn.data('bmr-id')}`);
    console.log(`  - BMR Number: ${$btn.data('bmr-number')}`);
});

// Check if batch selection JavaScript is loaded
if (typeof initBatchSelection === 'function') {
    console.log('✅ Batch selection JavaScript is loaded');
} else {
    console.log('❌ Batch selection JavaScript is not loaded');
}

console.log('Test complete');