

function getFileExtension(filePath) {
    // Extract the filename from the path
    const filename = filePath.split(/[\\/]/).pop(); // Handles both Windows and Unix paths
    // Split the filename by '.' and get the last part
    return filename.split('.').pop();
}


document.addEventListener('DOMContentLoaded', function(){
    // when the DOM is loaded
    // change_jazzmin_dome_direction(window.getComputedStyle(document.getElementsByTagName("html")[0]).direction);
    setTimeout(() => {
        file_input_tag_jazzmin();
    }, 1000);
    // get the import file input (for import and export)
    try {
        var file_input = document.getElementById("id_import_file");
        // will store the file extension
        var file_ex;
        // add event so when the file is loaded will execute
        file_input.addEventListener("change", function(e) {
            // get the file extension using getFileExtension function
            file_ex = getFileExtension(file_input.value);
            // insert the file extension into the displayed span tag to the user can see it (for frontend)
            document.getElementById("select2-id_format-container").innerHTML = file_ex;
            // get all the option tag inside the import file extensions select box
            // for backend
            var option_tag = document.querySelectorAll("#id_format > option");
            // loop through all the the option tags
            for(var i = 0; i < option_tag.length; i++) {
                // find the tag innerHTML that matches the file_ex value
                if(option_tag[i].innerHTML == file_ex) {
                    // make this option tag selected
                    option_tag[i].selected = true;
                    
                }
            }
        });
    } catch (e) {

    }
});


function file_input_tag_jazzmin() {
    try {
        let file_upload_classes = document.getElementsByClassName("guess_format");
        // update this  function when the remove button is pressed
        for (let i = 0; i < file_upload_classes.length; i++){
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

