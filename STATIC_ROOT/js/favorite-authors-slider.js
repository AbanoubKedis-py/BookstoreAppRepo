let favorite_authors_slider_counter;
let favorite_authors_slider_mouse_pressed;
let favorite_authors_max_counter;
let favorite_authors_slider_click_start_here;
let favorite_authors_slider_click_stop_here;
let favorite_authors_slider_position_x_start;
let favorite_authors_slider_position_x_start_and_moving;
let favorite_authors_slider;
let favorite_authors_slider_external;
let favorite_authors_slider_percent_of_moving;
let favorite_authors_slider_how_many_movements;
let favorite_authors_slider_range_of_movement;


function favorite_authors_initialize_variable_on_window_load(){
    favorite_authors_slider_counter = 0;
    favorite_authors_max_counter = document.querySelectorAll(".favorite-authors-slider-item").length - 1;
    favorite_authors_slider_click_start_here = 0;
    favorite_authors_slider_click_stop_here = 0;
    favorite_authors_slider_position_x_start = 0;
    favorite_authors_slider_position_x_start_and_moving = 0;
    favorite_authors_slider_how_many_movements = 0;
    favorite_authors_slider = document.getElementsByClassName("favorite-authors-slider-internal-frame")[0];
    favorite_authors_slider_external = document.getElementsByClassName("favorite-authors-slider-external-frame")[0];
    favorite_authors_slider_mouse_pressed = false;
    favorite_authors_slider_window_resize();
    favorite_authors_slider_return_to_normal();
}


function favorite_authors_slider_return_to_normal(){
    favorite_authors_slider.classList.add("transition-03s");
    favorite_authors_slider.style.transform = "translateX(-" + favorite_authors_slider_counter*favorite_authors_slider_percent_of_moving*100 +"%)";
    favorite_authors_slider_position_x_start_and_moving = parseInt(favorite_authors_slider_counter*(favorite_authors_slider_percent_of_moving*favorite_authors_slider.clientWidth));
}


function favorite_authors_slider_window_resize(){
    if (window.innerWidth > 1359) {
        favorite_authors_slider_percent_of_moving = 100/5/100;
        favorite_authors_slider_range_of_movement = 3;
    } else if (window.innerWidth < 1360 && window.innerWidth > 909) {
        favorite_authors_slider_percent_of_moving = 100/4/100;
        favorite_authors_slider_range_of_movement = 2;
    } else if (window.innerWidth < 910 && window.innerWidth > 610) {
        favorite_authors_slider_percent_of_moving = 100/2/100;
        favorite_authors_slider_range_of_movement = 0;
    } else {
        favorite_authors_slider_percent_of_moving = 100/100;
        favorite_authors_slider_range_of_movement = 0;
    }
    favorite_authors_slider_counter = 0;
    favorite_authors_slider_click_start_here = 0;
    favorite_authors_slider_click_stop_here = 0;
    favorite_authors_slider_position_x_start = 0;
    favorite_authors_slider_position_x_start_and_moving = 0;
    favorite_authors_slider_mouse_pressed = false;
    favorite_authors_slider_return_to_normal();
}

window.onload = favorite_authors_initialize_variable_on_window_load();
window.addEventListener("resize", favorite_authors_slider_window_resize);


favorite_authors_slider_external.addEventListener("mousedown", function (e){ 
    favorite_authors_slider_mouse_pressed = true;
    favorite_authors_slider_click_start_here = e.clientX;
    favorite_authors_slider_position_x_start = e.clientX + favorite_authors_slider_position_x_start_and_moving;
});

favorite_authors_slider_external.addEventListener("mousemove", function (e){
    if(favorite_authors_slider_mouse_pressed){
        favorite_authors_slider.classList.add("pointer-event-none");
        favorite_authors_slider.classList.remove("transition-03s");
        favorite_authors_slider_position_x_start_and_moving = e.clientX - favorite_authors_slider_position_x_start;
        favorite_authors_slider.style.transform = "translateX(" + favorite_authors_slider_position_x_start_and_moving + "px)";
    }
});


favorite_authors_slider_external.addEventListener("mouseup", function(e){
    favorite_authors_slider.classList.add("transition-03s");
    favorite_authors_slider.classList.remove("pointer-event-none");
    favorite_authors_slider_mouse_pressed = false;
    favorite_authors_slider_click_stop_here = e.clientX;
    if (window.innerWidth < 611) {
        favorite_authors_slider_how_many_movements = parseInt((favorite_authors_slider_click_stop_here - favorite_authors_slider_click_start_here)/(0.5*favorite_authors_slider.clientWidth));
    } else {
        favorite_authors_slider_how_many_movements = parseInt((favorite_authors_slider_click_stop_here - favorite_authors_slider_click_start_here)/(favorite_authors_slider_percent_of_moving*favorite_authors_slider.clientWidth));
    }

    if (favorite_authors_slider_how_many_movements < 0) {
        if (favorite_authors_slider_counter + Math.abs(favorite_authors_slider_how_many_movements) <= favorite_authors_max_counter - favorite_authors_slider_range_of_movement) {
            favorite_authors_slider_counter +=  Math.abs(favorite_authors_slider_how_many_movements);
            favorite_authors_slider_return_to_normal();
        } else {
            favorite_authors_slider_return_to_normal();
        }
    } else if (favorite_authors_slider_how_many_movements > 0) {
        if (favorite_authors_slider_counter - Math.abs(favorite_authors_slider_how_many_movements) >= 0) {
            favorite_authors_slider_counter -=  Math.abs(favorite_authors_slider_how_many_movements);
            favorite_authors_slider_return_to_normal();
        } else {
            favorite_authors_slider_return_to_normal();
        }
    } else {
        favorite_authors_slider_return_to_normal()
    }
});

favorite_authors_slider_external.addEventListener("mouseleave", function(e) {
    if(favorite_authors_slider_mouse_pressed) {
        favorite_authors_slider.classList.remove("pointer-event-none");
        favorite_authors_slider.classList.add("transition-03s");
    favorite_authors_slider_mouse_pressed = false;
    favorite_authors_slider_click_stop_here = e.clientX;
    if (window.innerWidth < 611) {
        favorite_authors_slider_how_many_movements = parseInt((favorite_authors_slider_click_stop_here - favorite_authors_slider_click_start_here)/(0.5*favorite_authors_slider.clientWidth));
    } else {
        favorite_authors_slider_how_many_movements = parseInt((favorite_authors_slider_click_stop_here - favorite_authors_slider_click_start_here)/(favorite_authors_slider_percent_of_moving*favorite_authors_slider.clientWidth));
    }

    if (favorite_authors_slider_how_many_movements < 0) {
        if (favorite_authors_slider_counter + Math.abs(favorite_authors_slider_how_many_movements) < favorite_authors_max_counter - favorite_authors_slider_range_of_movement) {
            favorite_authors_slider_counter +=  Math.abs(favorite_authors_slider_how_many_movements);
            favorite_authors_slider_return_to_normal();
        } else {
            favorite_authors_slider_return_to_normal();
        }
    } else if (favorite_authors_slider_how_many_movements > 0) {
        if (favorite_authors_slider_counter - Math.abs(favorite_authors_slider_how_many_movements) >= 0) {
            favorite_authors_slider_counter -=  Math.abs(favorite_authors_slider_how_many_movements);
            favorite_authors_slider_return_to_normal();
        } else {
            favorite_authors_slider_return_to_normal();
        }
    } else {
        favorite_authors_slider_return_to_normal()
    }
    }
})


favorite_authors_slider_external.addEventListener("touchstart", (e) =>{ 
    favorite_authors_slider_mouse_pressed = true;
     [...e.changedTouches].forEach((touch) => {
        favorite_authors_slider_click_start_here = touch.pageX;
        favorite_authors_slider_position_x_start = touch.pageX + favorite_authors_slider_position_x_start_and_moving;
     });
    
});

favorite_authors_slider_external.addEventListener("touchmove", (e) =>{
    if(favorite_authors_slider_mouse_pressed){
        favorite_authors_slider.classList.add("pointer-event-none");
        favorite_authors_slider.classList.remove("transition-03s");
         [...e.changedTouches].forEach((touch) => {
            favorite_authors_slider_position_x_start_and_moving = touch.pageX - favorite_authors_slider_position_x_start;
         });
        favorite_authors_slider.style.transform = "translateX(" + favorite_authors_slider_position_x_start_and_moving + "px)";
    }
});


favorite_authors_slider_external.addEventListener("touchend", (e) =>{
    favorite_authors_slider.classList.add("transition-03s");
    favorite_authors_slider.classList.remove("pointer-event-none");
    favorite_authors_slider_mouse_pressed = false;
     [...e.changedTouches].forEach((touch) => {
        favorite_authors_slider_click_stop_here = touch.pageX;
     });
    
    if (window.innerWidth < 611) {
        favorite_authors_slider_how_many_movements = parseInt((favorite_authors_slider_click_stop_here - favorite_authors_slider_click_start_here)/(0.5*favorite_authors_slider.clientWidth));
    } else {
        favorite_authors_slider_how_many_movements = parseInt((favorite_authors_slider_click_stop_here - favorite_authors_slider_click_start_here)/(favorite_authors_slider_percent_of_moving*favorite_authors_slider.clientWidth));
    }

    if (favorite_authors_slider_how_many_movements < 0) {
        if (favorite_authors_slider_counter + Math.abs(favorite_authors_slider_how_many_movements) <= favorite_authors_max_counter - favorite_authors_slider_range_of_movement) {
            favorite_authors_slider_counter +=  Math.abs(favorite_authors_slider_how_many_movements);
            favorite_authors_slider_return_to_normal();
        } else {
            favorite_authors_slider_return_to_normal();
        }
    } else if (favorite_authors_slider_how_many_movements > 0) {
        if (favorite_authors_slider_counter - Math.abs(favorite_authors_slider_how_many_movements) >= 0) {
            favorite_authors_slider_counter -=  Math.abs(favorite_authors_slider_how_many_movements);
            favorite_authors_slider_return_to_normal();
        } else {
            favorite_authors_slider_return_to_normal();
        }
    } else {
        favorite_authors_slider_return_to_normal()
    }
});

// moving slider using btns lef and right
function favorite_authors_slider_moving_using_btn_LR(left=true) {
    if(left) {
        if(favorite_authors_slider_counter - 1 >=0 ) {
            favorite_authors_slider_counter--;
            favorite_authors_slider_return_to_normal();
        }
    } else {
        if (window.innerWidth < 611) {
            if(favorite_authors_slider_counter + 1 <= favorite_authors_max_counter - favorite_authors_slider_range_of_movement) {
                favorite_authors_slider_counter++;
                favorite_authors_slider_return_to_normal();
            }
        } else {
            if(favorite_authors_slider_counter + 1 < favorite_authors_max_counter - favorite_authors_slider_range_of_movement) {
                favorite_authors_slider_counter++;
                favorite_authors_slider_return_to_normal();
            }
        }
        
    }
}
