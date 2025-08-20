document.addEventListener('DOMContentLoaded', function() {
    const copied_input1 = document.getElementById('id_aat_name'); // Adjust the ID based on your field name
    const pasted_input1 = document.getElementById('id_aat_name_en'); // Adjust the ID based on your field name

    const copied_input2 = document.getElementById('id_aat_description'); // Adjust the ID based on your field name
    const pasted_input2 = document.getElementById('id_aat_description_en'); // Adjust the ID based on your field name

    if (copied_input1 && pasted_input1) {
        copied_input1.addEventListener('input', function() {
            pasted_input1.value = copied_input1.value; // Set the value of pasted_input1 to the value of copied_input1
        });
    }
    if (copied_input2 && pasted_input2) {
        copied_input2.addEventListener('input', function() {
            pasted_input2.value = copied_input2.value; // Set the value of pasted_input2 to the value of copied_input2
        });
    }
});