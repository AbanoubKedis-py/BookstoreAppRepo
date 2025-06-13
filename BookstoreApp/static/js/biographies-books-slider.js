let biographies_books_slider_counter;
let biographies_books_slider_mouse_pressed;
let biographies_books_max_counter;
let biographies_books_slider_click_start_here;
let biographies_books_slider_click_stop_here;
let biographies_books_slider_position_x_start;
let biographies_books_slider_position_x_start_and_moving;
let biographies_books_slider;
let biographies_books_slider_btn_dots;
let biographies_books_slider_btn_dots_add_when_window_resize;
let biographies_books_slider_percent_of_moving;
let biographies_books_slider_how_many_movements;
let window_first_resize;
let window_second_resize;


function biographies_books_slider_btn_dots_added_window_resize(resize_not_from_event_listener=false) {

    // Verify the internal width of the window to know how many slider btn dots needed to be added
    // For width grater than 1359px, we do not need any other dot btn to add and should remove the over needed dot btn
    // For width between 1359px and 910 px, we should add only one dot btn
    // For width smaller than 909px, we should add only 2 dot btn
    //insertAdjacentHTML("afterend",`<span class="best-of-the-weak-slider-btn slider-btn-dots" onclick="best_of_week_slider_to_move_using_dots_btns(${max_best_of_week_counter-1});" id="biographies-books-slider-btn-last-added-1"></span>`);
    if (window.innerWidth > 1359) {
        biographies_books_slider_percent_of_moving = 100/3/100;
        if(document.getElementById("biographies-books-slider-btn-last-added-1") != null) document.getElementById("biographies-books-slider-btn-last-added-1").remove();
        if(document.getElementById("biographies-books-slider-btn-last-added-2") != null) document.getElementById("biographies-books-slider-btn-last-added-2").remove();
        window_first_resize = false;
        window_second_resize = false;
    } else if (window.innerWidth <= 1359 && window.innerWidth > 909) {
        biographies_books_slider_percent_of_moving = 100/2/100;
        if(document.getElementById("biographies-books-slider-btn-last-added-2") != null){
            document.getElementById("biographies-books-slider-btn-last-added-2").remove();
            window_second_resize = false;
        }
        if(!window_first_resize && !window_second_resize) {
            window_first_resize = true;
            biographies_books_slider_btn_dots_add_when_window_resize.insertAdjacentHTML("afterend",`<span class="biographies-books-slider-btn slider-btn-dots" onclick="biographies_books_slider_to_move_using_dots_btns(${biographies_books_max_counter-1});" id="biographies-books-slider-btn-last-added-1"></span>`);
        } else {
            if(window_first_resize && window_second_resize) {
                window_first_resize = false;
                document.getElementById("biographies-books-slider-btn-last-added-1").remove();
            }
        }
    } else{
        biographies_books_slider_percent_of_moving = 100/100;
        if(resize_not_from_event_listener === true) {
            window_first_resize = true;
            biographies_books_slider_btn_dots_add_when_window_resize.insertAdjacentHTML("afterend",`<span class="biographies-books-slider-btn slider-btn-dots" onclick="biographies_books_slider_to_move_using_dots_btns(${biographies_books_max_counter-1});" id="biographies-books-slider-btn-last-added-1"></span>`);
        } 
        if(!window_second_resize && window_first_resize) {
            window_second_resize = true;
            document.getElementById("biographies-books-slider-btn-last-added-1").insertAdjacentHTML("afterend",`<span class="biographies-books-slider-btn slider-btn-dots" onclick="biographies_books_slider_to_move_using_dots_btns(${biographies_books_max_counter});" id="biographies-books-slider-btn-last-added-2"></span>`);
        } else {
            if(window_second_resize && !window_first_resize) {
                window_second_resize = false;
                document.getElementById("biographies-books-slider-btn-last-added-2").remove();
            }
        }

        
        
    }
    biographies_books_slider_btn_dot_active_change_on_moving(biographies_books_slider_counter, null);
    biographies_books_slider_counter = 0;
    biographies_books_slider_click_start_here = 0;
    biographies_books_slider_click_stop_here = 0;
    biographies_books_slider_position_x_start = 0;
    biographies_books_slider_position_x_start_and_moving = 0;
    biographies_books_slider_mouse_pressed = false;
    biographies_books_slider_btn_dot_active_change_on_moving(null,biographies_books_slider_counter);
    biographies_books_slider_return_to_normal();
}

function initialize_variable_on_window_load(){
    // Initializing variables
    biographies_books_slider_counter = 0;
    biographies_books_max_counter = document.querySelectorAll(".biographies-books-slider-item").length - 1;
    biographies_books_slider_click_start_here = 0;
    biographies_books_slider_click_stop_here = 0;
    biographies_books_slider_position_x_start = 0;
    biographies_books_slider_position_x_start_and_moving = 0;
    biographies_books_slider_how_many_movements = 0;
    biographies_books_slider = document.getElementsByClassName("biographies-books-slider-internal-frame")[0];
    biographies_books_slider_external = document.getElementsByClassName("biographies-books-slider")[0];
    biographies_books_slider_btn_dots = document.getElementsByClassName("biographies-books-slider-btn");
    biographies_books_slider_btn_dots_add_when_window_resize = document.getElementById("biographies-books-slider-btn-last");
    window_first_resize = false;
    window_second_resize = false;
    biographies_books_slider_mouse_pressed = false;
    biographies_books_slider_btn_dots_added_window_resize(true);
    biographies_books_slider_return_to_normal();

}

function biographies_books_slider_btn_dot_active_change_on_moving(before_moving=null,after_moving=null) {
    if(before_moving != null) biographies_books_slider_btn_dots[before_moving].classList.remove("active-slider-btn-dots");
    if(after_moving != null) biographies_books_slider_btn_dots[after_moving].classList.add("active-slider-btn-dots");
}


window.onload = initialize_variable_on_window_load();
window.addEventListener("resize", biographies_books_slider_btn_dots_added_window_resize);

function biographies_books_slider_return_to_normal() {
    biographies_books_slider.classList.add("transition-03s");
    biographies_books_slider.style.transform = "translateX(-" + biographies_books_slider_counter*biographies_books_slider_percent_of_moving*100 +"%)";
    biographies_books_slider_position_x_start_and_moving = parseInt(biographies_books_slider_counter*(biographies_books_slider_percent_of_moving*biographies_books_slider.clientWidth));
}

biographies_books_slider_external.addEventListener("mousedown", function(e){
    biographies_books_slider_mouse_pressed = true;
    biographies_books_slider_click_start_here = e.clientX;
    biographies_books_slider_position_x_start = e.clientX + biographies_books_slider_position_x_start_and_moving;
});

biographies_books_slider_external.addEventListener("mousemove", function(e){
    if(biographies_books_slider_mouse_pressed) {
        biographies_books_slider.classList.add("pointer-event-none");
        biographies_books_slider.classList.remove("transition-03s");
        biographies_books_slider_position_x_start_and_moving = e.clientX - biographies_books_slider_position_x_start;
        biographies_books_slider.style.transform = "translateX(" + biographies_books_slider_position_x_start_and_moving + "px)";
    }
});

biographies_books_slider_external.addEventListener("mouseup", function(e){
    biographies_books_slider_mouse_pressed = false;
    biographies_books_slider.classList.add("transition-03s");
    biographies_books_slider.classList.remove("pointer-event-none");
    biographies_books_slider_click_stop_here = e.clientX;
    // If the screen is a phone screen, then the percentage of movement will be fixed at 0.5
    if(window.innerWidth < 910) biographies_books_slider_how_many_movements = parseInt((biographies_books_slider_click_stop_here-biographies_books_slider_click_start_here)/(0.5*biographies_books_slider.clientWidth));
    else biographies_books_slider_how_many_movements = parseInt((biographies_books_slider_click_stop_here-biographies_books_slider_click_start_here)/(biographies_books_slider_percent_of_moving*biographies_books_slider.clientWidth));
    if (biographies_books_slider_how_many_movements < 0) {
        if (biographies_books_slider_counter + Math.abs(biographies_books_slider_how_many_movements) < biographies_books_max_counter-1) {
            
            biographies_books_slider_btn_dot_active_change_on_moving(biographies_books_slider_counter,null);
            biographies_books_slider_counter += Math.abs(biographies_books_slider_how_many_movements);
            biographies_books_slider_btn_dot_active_change_on_moving(null,biographies_books_slider_counter);
            biographies_books_slider_return_to_normal();
        } else {
            biographies_books_slider_return_to_normal();
        }
    } else if (biographies_books_slider_how_many_movements > 0) {
        if (biographies_books_slider_counter - Math.abs(biographies_books_slider_how_many_movements) >=0 ) {
            biographies_books_slider_btn_dot_active_change_on_moving(biographies_books_slider_counter,null);
            biographies_books_slider_counter -= Math.abs(biographies_books_slider_how_many_movements);
            biographies_books_slider_btn_dot_active_change_on_moving(null,biographies_books_slider_counter);        

            biographies_books_slider_return_to_normal();
        } else {
            biographies_books_slider_return_to_normal();
        }
    } else {
        biographies_books_slider_return_to_normal();
    }
});

biographies_books_slider_external.addEventListener("mouseleave", function(e){
    if(biographies_books_slider_mouse_pressed) {
        biographies_books_slider_mouse_pressed = false;
        biographies_books_slider.classList.add("transition-03s");
        biographies_books_slider.classList.remove("pointer-event-none");
    biographies_books_slider_click_stop_here = e.clientX;
    // If the screen is a phone screen, then the percentage of movement will be fixed at 0.5
    if(window.innerWidth < 910) biographies_books_slider_how_many_movements = parseInt((biographies_books_slider_click_stop_here-biographies_books_slider_click_start_here)/(0.5*biographies_books_slider.clientWidth));
    else biographies_books_slider_how_many_movements = parseInt((biographies_books_slider_click_stop_here-biographies_books_slider_click_start_here)/(biographies_books_slider_percent_of_moving*biographies_books_slider.clientWidth));
    if (biographies_books_slider_how_many_movements < 0) {
        if (biographies_books_slider_counter + Math.abs(biographies_books_slider_how_many_movements) < biographies_books_max_counter-1) {
            
            biographies_books_slider_btn_dot_active_change_on_moving(biographies_books_slider_counter,null);
            biographies_books_slider_counter += Math.abs(biographies_books_slider_how_many_movements);
            biographies_books_slider_btn_dot_active_change_on_moving(null,biographies_books_slider_counter);
            biographies_books_slider_return_to_normal();
        } else {
            biographies_books_slider_return_to_normal();
        }
    } else if (biographies_books_slider_how_many_movements > 0) {
        if (biographies_books_slider_counter - Math.abs(biographies_books_slider_how_many_movements) >=0 ) {
            biographies_books_slider_btn_dot_active_change_on_moving(biographies_books_slider_counter,null);
            biographies_books_slider_counter -= Math.abs(biographies_books_slider_how_many_movements);
            biographies_books_slider_btn_dot_active_change_on_moving(null,biographies_books_slider_counter);        

            biographies_books_slider_return_to_normal();
        } else {
            biographies_books_slider_return_to_normal();
        }
    } else {
        biographies_books_slider_return_to_normal();
    }
    }
});

// Using touch screen
biographies_books_slider_external.addEventListener("touchstart", (e) =>{
    biographies_books_slider_mouse_pressed = true;
    [...e.changedTouches].forEach((touch) => {
        biographies_books_slider_click_start_here = touch.pageX;
    biographies_books_slider_position_x_start = touch.pageX + biographies_books_slider_position_x_start_and_moving;
    });
    
});

biographies_books_slider_external.addEventListener("touchmove", (e) =>{
    if(biographies_books_slider_mouse_pressed) {
        biographies_books_slider.classList.add("pointer-event-none");
        biographies_books_slider.classList.remove("transition-03s");
        [...e.changedTouches].forEach((touch) => {
            biographies_books_slider_position_x_start_and_moving = touch.pageX - biographies_books_slider_position_x_start;
        });
        
        biographies_books_slider.style.transform = "translateX(" + biographies_books_slider_position_x_start_and_moving + "px)";
    }
});

biographies_books_slider_external.addEventListener("touchend", (e) =>{
    biographies_books_slider_mouse_pressed = false;
    biographies_books_slider.classList.remove("pointer-event-none");
    biographies_books_slider.classList.add("transition-03s");
    [...e.changedTouches].forEach((touch) => {
        biographies_books_slider_click_stop_here = touch.pageX;
    });
    
    // If the screen is a phone screen, then the percentage of movement will be fixed at 0.5
    if(window.innerWidth < 910) biographies_books_slider_how_many_movements = parseInt((biographies_books_slider_click_stop_here-biographies_books_slider_click_start_here)/(0.5*biographies_books_slider.clientWidth));
    else biographies_books_slider_how_many_movements = parseInt((biographies_books_slider_click_stop_here-biographies_books_slider_click_start_here)/(biographies_books_slider_percent_of_moving*biographies_books_slider.clientWidth));
    if (biographies_books_slider_how_many_movements < 0) {
        if (biographies_books_slider_counter + Math.abs(biographies_books_slider_how_many_movements) < biographies_books_max_counter-1) {
            
            biographies_books_slider_btn_dot_active_change_on_moving(biographies_books_slider_counter,null);
            biographies_books_slider_counter += Math.abs(biographies_books_slider_how_many_movements);
            biographies_books_slider_btn_dot_active_change_on_moving(null,biographies_books_slider_counter);
            biographies_books_slider_return_to_normal();
        } else {
            biographies_books_slider_return_to_normal();
        }
    } else if (biographies_books_slider_how_many_movements > 0) {
        if (biographies_books_slider_counter - Math.abs(biographies_books_slider_how_many_movements) >=0 ) {
            biographies_books_slider_btn_dot_active_change_on_moving(biographies_books_slider_counter,null);
            biographies_books_slider_counter -= Math.abs(biographies_books_slider_how_many_movements);
            biographies_books_slider_btn_dot_active_change_on_moving(null,biographies_books_slider_counter);        

            biographies_books_slider_return_to_normal();
        } else {
            biographies_books_slider_return_to_normal();
        }
    } else {
        biographies_books_slider_return_to_normal();
    }
});

function biographies_books_slider_to_move_using_dots_btns(index = 0) {
    if (index > biographies_books_slider_counter) {
        biographies_books_slider_btn_dot_active_change_on_moving(biographies_books_slider_counter,null);
        biographies_books_slider_counter = index;
        biographies_books_slider_return_to_normal()
        biographies_books_slider_btn_dot_active_change_on_moving(null,biographies_books_slider_counter);
    } else {
        biographies_books_slider_btn_dot_active_change_on_moving(biographies_books_slider_counter,null);
        biographies_books_slider_counter = index;
        biographies_books_slider_return_to_normal()
        biographies_books_slider_btn_dot_active_change_on_moving(null,biographies_books_slider_counter);
    }
}


