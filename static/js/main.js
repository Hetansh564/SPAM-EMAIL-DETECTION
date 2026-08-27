function init() {
    // -----------------------------------------------------------------
    // Deletion Confirmations
    // -----------------------------------------------------------------
    const deleteForms = document.querySelectorAll('.delete-form');
    deleteForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!confirm('Are you sure you want to delete this scan entry from database history?')) {
                e.preventDefault();
            }
        });
    });

    const clearAllForm = document.getElementById('clear-all-form');
    if (clearAllForm) {
        clearAllForm.addEventListener('submit', function(e) {
            if (!confirm('WARNING: Are you sure you want to clear ALL scan history? This action cannot be reversed.')) {
                e.preventDefault();
            }
        });
    });
}

// Check document readystate
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
