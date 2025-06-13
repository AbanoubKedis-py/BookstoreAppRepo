document.addEventListener("DOMContentLoaded", function(){
    file_input_tag();
    
    
    
});


function file_input_tag() {
    try {
        let file_upload_classes = document.getElementsByClassName("guess_format");
        // update this  function when the remove button is pressed
        for (let i = 0; i < file_upload_classes.length; i++){
            make_input_row_display_none(i);
            file_upload_classes[i].addEventListener("dragover", function(event){
                // add the class
                file_upload_classes[i].classList.add("border-dashed-green");

            });
            file_upload_classes[i].addEventListener("dragleave", function(event){
                // remove the class
                file_upload_classes[i].classList.remove("border-dashed-green");
            });
            // when the input tag is changed (the element is dropped inside it)
            file_upload_classes[i].addEventListener("change", function(event){
                // add the class
                file_upload_classes[i].classList.add("border-dashed-green");
            });
        }
    } catch (e) {}
}