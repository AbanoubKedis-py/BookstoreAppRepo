
document.addEventListener("DOMContentLoaded", function(){
    image_zoom_effect();
});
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

