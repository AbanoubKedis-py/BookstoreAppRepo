(function () {
    const SELECTOR = 'select[data-status-descriptions]';

    function updateDescription(selectEl) {
        if (!selectEl) return;

        const targetSelector = selectEl.dataset.descriptionTarget;
        if (!targetSelector) return;

        const targetEl = document.querySelector(targetSelector);
        if (!targetEl) return;

        let descriptions = {};
        try {
            descriptions = JSON.parse(selectEl.dataset.statusDescriptions || '{}');
        } catch (err) {
            console.error('Invalid JSON in data-status-descriptions:', err);
            return;
        }

        const fallback = selectEl.dataset.emptyDescription || 'No description available.';
        targetEl.textContent = descriptions[selectEl.value] || fallback;
    }

    function init() {
        document.querySelectorAll(SELECTOR).forEach(updateDescription);

        // 1. Native DOM change event (standard Django Admin)
        document.addEventListener('change', function (event) {
            if (event.target.matches(SELECTOR)) {
                updateDescription(event.target);
            }
        });

        // 2. jQuery / Select2 change event (Jazzmin, Select2, etc.)
        const $ = window.jQuery || (window.django && window.django.jQuery);
        if ($) {
            $(document).on('change select2:select', SELECTOR, function () {
                updateDescription(this);
            });
        }
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();