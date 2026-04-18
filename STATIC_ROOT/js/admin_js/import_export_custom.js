document.addEventListener("DOMContentLoaded", function () {
    // Select the input element by its name attribute
    const inputEl = document.querySelectorAll("input[name=\"_export-item\"]")[0];
    console.log("Connected 112")
    console.log(inputEl)
    // Check if it exists before applying styles or classes
    if (inputEl) {
    console.log(inputEl[0]);
    // Add one or more CSS classes
    inputEl.classList.add('btn', 'btn-block', 'btn-outline-secondary', 'btn-sm');

    // (Optional) Apply inline styles as well
    }
});

