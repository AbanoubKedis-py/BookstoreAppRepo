function copyInputTextValueTo(copiedInputId, pastedInputId) {
    const copied_input = document.getElementById("" + copiedInputId); // Adjust the ID based on your field name
    const pasted_input = document.getElementById("" + pastedInputId); // Adjust the ID based on your field name

    if (copied_input && pasted_input) {
        copied_input.addEventListener('input', function() {
            pasted_input.value = copied_input.value; // Set the value of pasted_input to the value of copied_input
        });
    }
}