function inputNumberRangeNotExceed(inputID, min, max) {
    const inputElement = document.getElementById(inputID);
    inputElement.addEventListener("input", function() {
        if (parseInt(this.value) < parseInt(min) || parseInt(this.value) > parseInt(max)) {
            this.value = min;
        }
    });
}