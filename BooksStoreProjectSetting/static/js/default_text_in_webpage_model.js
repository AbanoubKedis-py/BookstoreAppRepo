
document.addEventListener('DOMContentLoaded', function() {
    const input1 = document.getElementById('id_dtw_text'); // Adjust the ID based on your field name
    const input2 = document.getElementById('id_dtw_text_en'); // Adjust the ID based on your field name

    if (input1 && input2) {
        input1.addEventListener('input', function() {
            input2.value = input1.value; // Set the value of input2 to the value of input1
        });
    }
});