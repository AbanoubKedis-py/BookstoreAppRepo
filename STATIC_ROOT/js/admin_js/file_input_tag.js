
const imageExtensions = [
    ".jpg",  // JPEG image
    ".jpeg", // JPEG image
    ".png",  // Portable Network Graphics
    ".gif",  // Graphics Interchange Format
    ".bmp",  // Bitmap image
    ".tiff", // Tagged Image File Format
    ".tif",  // Tagged Image File Format
    ".webp", // WebP image
    ".heic", // High Efficiency Image Format (common on macOS)
    ".heif", // High Efficiency Image Format (common on macOS)
    ".ico",  // Icon file
    ".svg",  // Scalable Vector Graphics
    ".psd",  // Adobe Photoshop Document
    ".raw",  // Raw image formats (e.g., Canon CR2, Nikon NEF)
    ".dng",  // Digital Negative (Adobe)
    ".jp2",  // JPEG 2000
    ".j2k",  // JPEG 2000
    ".jpf",  // JPEG 2000
    ".jpx",  // JPEG 2000
    ".jpm",  // JPEG 2000
    ".mj2",  // Motion JPEG 2000
    ".arw",  // Sony Alpha Raw
    ".cr2",  // Canon Raw
    ".nef",  // Nikon Raw
    ".orf",  // Olympus Raw
    ".rw2",  // Panasonic Raw
    ".pef",  // Pentax Raw
    ".srw",  // Samsung Raw
    ".raf",  // Fujifilm Raw
    ".dds",  // DirectDraw Surface (used in games)
    ".exr",  // OpenEXR (high dynamic range image format)
    ".hdr",  // High Dynamic Range image
    ".ppm",  // Portable Pixmap
    ".pgm",  // Portable Graymap
    ".pbm",  // Portable Bitmap
    ".pnm",  // Portable Anymap
    ".xbm",  // X BitMap
    ".xpm",  // X PixMap
    ".cur",  // Cursor file (Windows)
    ".icns", // Apple Icon Image (macOS)
];

const videoExtensions = [".mp4",".mkv",".avi",".mov",".wmv",".flv",".mpg",".mpeg",".m4v",".3gp",".3g2",".asf",".divx",".xvid",".vob",".ogv",".webm",".ts",".m2ts",".mts",".mxf",".rm",".rmvb",".swf",".dv",".qt",".f4v",".f4p",".f4a",".f4b",
];
document.addEventListener("DOMContentLoaded", function(){
    file_input_tag();
    image_zoom_effect();
    make_input_row_display_none(0, true);
    setTimeout(() => {
        try {
            var add_new_btn = document.getElementsByClassName("add-row");
            for(let i = 0; i < add_new_btn.length; i++) {
                add_new_btn[i].children[0].addEventListener("click", function(){
                    file_input_tag();
                    image_zoom_effect();
                    make_input_row_display_none(0, true);
                    
                });
            }
            
        }  catch (e) {}
   }, 1000);
    
    
    
});

function getFileExtension(filePath) {
    // Extract the filename from the path
    const filename = filePath.split(/[\\/]/).pop(); // Handles both Windows and Unix paths
    // Split the filename by '.' and get the last part
    return filename.split('.').pop();
}


function file_input_tag() {
    try {
        let file_upload_classes = document.getElementsByClassName("file-upload");
        let imageZoom_file = document.getElementsByClassName("image-to-zoom");
        // update this  function when the remove button is pressed
        setTimeout(() => {
            var remove_btn = document.getElementsByClassName("inline-deletelink");
            for (let i = 0; i < remove_btn.length; i++) {
                remove_btn[i].addEventListener("click", function(){
                    file_input_tag();
                    image_zoom_effect();
                    make_input_row_display_none(i);
                });
            }
        }, 1000);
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
                // create a url for the uploaded image
                let imgLink = URL.createObjectURL(document.getElementById(this.id).files[0]);
                // the input tag must accept image or video
                if (file_upload_classes[i].accept.localeCompare("") == 1) {
                    // pass the url to image-to-zoom div tag to display it
                    // here pass to the image-to-zoom:after
                    // before passing the value to image-to-zoom, we check  if the uploaded file  is ann image, that its  extension matches (if specified) tha accept attribute

                    if(file_upload_classes[i].accept.split("/")[1].split(",").indexOf("." + getFileExtension(this.value)) != -1 && file_upload_classes[i].accept.split("/")[0] == "image") {

                        set_the_uploaded_image_to_be_displayed(imageZoom_file, file_upload_classes, i, imgLink);
                        
                    } 
                    // if an image put the accept, take any image extension
                    // the input tag must accept image
                    else if (imageExtensions.indexOf("." + getFileExtension(this.value)) != -1 && file_upload_classes[i].accept.split("/")[1].localeCompare("*") != -1 && file_upload_classes[i].accept.split("/")[0] == "image") {
                        set_the_uploaded_image_to_be_displayed(imageZoom_file, file_upload_classes, i, imgLink);
                        
                    } 
                    // the uploaded file is not an image
                    // the file tag mus accept videos
                    else if (videoExtensions.indexOf("." + getFileExtension(this.value)) != -1 && file_upload_classes[i].accept.split("/")[0] == "video") {
                        remove_input_row_display_none_and_add_href(i, "flex", imgLink);
                    } else {
                        if (file_upload_classes[i].accept.split("/")[1].split(",").indexOf("." + getFileExtension(this.value)) != -1) {
                            remove_input_row_display_none_and_add_href(i, "flex", imgLink);
                        }
                        
                    }
                }
                // any type of files
                else {
                    remove_input_row_display_none_and_add_href(i, "flex", imgLink);
                }
                
                
                
                
            });
        }
    } catch (e) {}
}

function set_the_uploaded_image_to_be_displayed(imageZoom_file, file_upload_classes, i, imgLink){
    if(imageZoom_file.length != file_upload_classes.length){
        imageZoom_file[i-1].style.setProperty("--url", "url(" + imgLink + ")");
        // the p tag that will be displayed none if the image is uploaded
        imageZoom_file[i-1].children[0].style.setProperty("--display-p", "none");
        // here pass to the child img tag
        // the image tag
        imageZoom_file[i-1].children[1].style.setProperty("--display-img", "block");
        imageZoom_file[i-1].children[1].src = imgLink;
    } else {
        imageZoom_file[i].style.setProperty("--url", "url(" + imgLink + ")");
        // the p tag that will be displayed none if the image is uploaded
        imageZoom_file[i].children[0].style.setProperty("--display-p", "none");
        // here pass to the child img tag
        // the image tag
        imageZoom_file[i].children[1].style.setProperty("--display-img", "block");
        imageZoom_file[i].children[1].src = imgLink;
    }
}

function image_zoom_effect() {
    try {
        let imageZoom = document.getElementsByClassName("image-to-zoom");
        for (let i = 0; i < imageZoom.length; i++){
            let zoom_in_percentage = 1;
            // to solve the malfunction of the mousemove event when the browser window is selected, by displaying the after pseudo element
            imageZoom[i].addEventListener("mouseover", function(event){
                document.getElementsByTagName("body")[0].classList.add("overflow-hidden");
                imageZoom[i].style.setProperty("--display", "block");
            });
            // calculate the zoom range
            imageZoom[i].addEventListener("mousemove", function(event){
                let pointer =  {
                    // 100 => 100%
                    x: (event.offsetX * 100) / imageZoom[i].offsetWidth,
                    y: (event.offsetY * 100) / imageZoom[i].offsetHeight
                }
                imageZoom[i].style.setProperty("--zoom-x", pointer.x + "%");
                imageZoom[i].style.setProperty("--zoom-y", pointer.y + "%");
                
            });
            // remove the effect when the mouse is out of teh range
            imageZoom[i].addEventListener("mouseout", function(event){
                imageZoom[i].style.setProperty("--display", "none");
                zoom_in_percentage = 1;
                document.getElementsByTagName("body")[0].classList.remove("overflow-hidden");
            });
            // increase the percentage of zooming using the mouse wheel
            imageZoom[i].addEventListener("wheel", function(event){
                if(event.deltaY < 0) {
                    zoom_in_percentage++;
                } else {
                    if(zoom_in_percentage>1){
                        zoom_in_percentage--;
                    }
                }
                if(zoom_in_percentage==1){
                    imageZoom[i].style.setProperty("--zoom-percentage", zoom_in_percentage*200 + "%");
                } else {
                    imageZoom[i].style.setProperty("--zoom-percentage", zoom_in_percentage*100 + "%");
                }
                
            });
        }
        
    } catch (e) {
    }
}

function make_input_row_display_none(i, all=false) {
    try {
        if(all) {
            let input_row = document.querySelectorAll(".row:has( > .col-sm-7 > .readonly > .file-to-display)");
            for (let j = 0; j < input_row.length; j++) {
                
                // set the display of the input row passed on file-to-display div element
                input_row.style.setProperty("--display-parent", window.getComputedStyle(document.getElementsByClassName("file-to-display")[j]).display);
            }
        } else {
            let input_row = document.querySelectorAll(".row:has( > .col-sm-7 > .readonly > .file-to-display)")[i];
            // set the display of the input row passed on file-to-display div element
            input_row.style.setProperty("--display-parent", window.getComputedStyle(document.getElementsByClassName("file-to-display")[i]).display);
        }
        
    } catch (e) {

    }
}

function remove_input_row_display_none_and_add_href(i, display, href) {
    try {
        var file_to_display_length = document.getElementsByClassName("file-to-display").length;
        var file_upload_length = document.getElementsByClassName("file-upload").length;
        var real_index = (i - (file_upload_length-file_to_display_length));
        let input_row = document.querySelectorAll(".row:has( > .col-sm-7 > .readonly > .file-to-display)");
        let file_to_display = document.getElementsByClassName("file-to-display");
        if (real_index > 0) {
            input_row = input_row[real_index];
            file_to_display = file_to_display[real_index];
        } else {
            input_row = input_row[i];
            file_to_display = file_to_display[i];
        }
        input_row.style.setProperty("--display-parent", display);
        file_to_display.children[0].href = href;
        file_to_display.style.setProperty("--display-parent", display); 
        
        
        // set the display of the input row passed on file-to-display div element
    } catch (e) {  
    }
}