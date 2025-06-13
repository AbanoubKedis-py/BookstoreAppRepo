let max_num_of_image_items_in_slider_product_gallery = document.querySelectorAll(".galley-slider-item").length;
let gallery_slider = document.getElementsByClassName("gallery-slider-internal-frame")[0];
let gallery_slider_external = document.getElementsByClassName("gallery-slider-external-frame")[0];
let galley_slider_item = document.getElementsByClassName("galley-slider-item");


let gallery_slider_counter = 0;
let gallery_slider_click_start_here = 0;
let gallery_slider_click_stop_here = 0;
let gallery_slider_how_many_slider_item_to_move = 0;
let gallery_slider_position_x_start_and_moving  = 0;
let gallery_slider_position_x_stop_to_move = 0
let gallery_slider_mouse_pressed = false;
let gallery_slider_percentage_of_moving = 0.5;
let gallery_slider_percentage_of_transform = 1.0;


function reset_slider_var() {
    gallery_slider_counter = 0;
    gallery_slider_click_start_here = 0;
    gallery_slider_click_stop_here = 0;
    gallery_slider_how_many_slider_item_to_move = 0;
    gallery_slider_position_x_start_and_moving  = 0;
    gallery_slider_position_x_stop_to_move = 0
    gallery_slider_mouse_pressed = false;
    gallery_slider_percentage_of_moving = 0.5;
    gallery_slider_percentage_of_transform = 1.0;
}


function slider_return_to_normal(percent_of_moving, slider_internal_fame, slider_counter) {
    slider_internal_fame.style.transform = "translateX(-" + slider_counter*percent_of_moving + "%)";
}

function slider_on_mouse_or_touch_down(event, touch) {
    gallery_slider_mouse_pressed = true;
    if(touch){
        gallery_slider_click_start_here = event.clientX;
        gallery_slider_position_x_stop_to_move = event.clientX + gallery_slider_position_x_start_and_moving;
    } else {
        gallery_slider_click_start_here = event.pageX;
        gallery_slider_position_x_stop_to_move = event.pageX + gallery_slider_position_x_start_and_moving;
    }
    
}

function slider_on_mouse_or_touch_move(event, touch){
    if(gallery_slider_mouse_pressed) {
        gallery_slider.classList.add("pointer-event-none");
        gallery_slider.classList.remove("transition-03s");
        if(touch) {
            gallery_slider_position_x_start_and_moving = event.pageX - gallery_slider_position_x_stop_to_move;
        } else {
            gallery_slider_position_x_start_and_moving = event.clientX - gallery_slider_position_x_stop_to_move;
        }
        gallery_slider.style.transform = "translateX(" + gallery_slider_position_x_start_and_moving + "px)";
    }
}

function slider_on_mouse_up_or_leave(event, touch) {
    gallery_slider_mouse_pressed = false;
    gallery_slider.classList.add("transition-03s");
    if(touch) {
        gallery_slider_click_stop_here = event.pageX;
    } else {
        gallery_slider_click_stop_here = event.clientX;
    }
    gallery_slider_how_many_slider_item_to_move = parseInt((gallery_slider_click_stop_here - gallery_slider_click_start_here)/(gallery_slider_percentage_of_moving*gallery_slider.clientWidth));
    if(gallery_slider_how_many_slider_item_to_move < 0){
        if(gallery_slider_counter + Math.abs(gallery_slider_how_many_slider_item_to_move) < max_num_of_image_items_in_slider_product_gallery) {
            gallery_slider_counter+= Math.abs(gallery_slider_how_many_slider_item_to_move);
            change_gallery_image_btn(gallery_slider_counter, true, gallery_slider_counter - Math.abs(gallery_slider_how_many_slider_item_to_move));
            slider_return_to_normal(100*gallery_slider_percentage_of_transform,gallery_slider, gallery_slider_counter);
            gallery_slider_position_x_start_and_moving = parseInt(gallery_slider_counter*(gallery_slider_percentage_of_transform*gallery_slider.clientWidth));
        } else {
            slider_return_to_normal(100*gallery_slider_percentage_of_transform,gallery_slider, gallery_slider_counter);
            gallery_slider_position_x_start_and_moving = parseInt(gallery_slider_counter*(gallery_slider_percentage_of_transform*gallery_slider.clientWidth));
        }
    } else if(gallery_slider_how_many_slider_item_to_move > 0) {
        if (gallery_slider_counter - gallery_slider_how_many_slider_item_to_move >=0) {
            gallery_slider_counter -= Math.abs(gallery_slider_how_many_slider_item_to_move);
            change_gallery_image_btn(gallery_slider_counter, true, gallery_slider_counter + Math.abs(gallery_slider_how_many_slider_item_to_move));
            slider_return_to_normal(100*gallery_slider_percentage_of_transform,gallery_slider, gallery_slider_counter);
            gallery_slider_position_x_start_and_moving = parseInt(gallery_slider_counter*(gallery_slider_percentage_of_transform*gallery_slider.clientWidth));
        } else {
            slider_return_to_normal(100*gallery_slider_percentage_of_transform,gallery_slider, gallery_slider_counter);
            gallery_slider_position_x_start_and_moving = parseInt(gallery_slider_counter*(gallery_slider_percentage_of_transform*gallery_slider.clientWidth));
        }
    } else {
        slider_return_to_normal(100*gallery_slider_percentage_of_transform,gallery_slider, gallery_slider_counter);
        gallery_slider_position_x_start_and_moving = parseInt(gallery_slider_counter*(gallery_slider_percentage_of_transform*gallery_slider.clientWidth));
    }
}

// mouse events 
gallery_slider_external.addEventListener("mousedown", slider_on_mouse_or_touch_down, false);

gallery_slider_external.addEventListener("mousemove", slider_on_mouse_or_touch_move, false);

gallery_slider_external.addEventListener("mouseup", function(e) {
    slider_on_mouse_up_or_leave(e, false);
    gallery_slider.classList.remove("pointer-event-none");

});
gallery_slider_external.addEventListener("mouseleave", function(e) {
    if (gallery_slider_mouse_pressed){
        slider_on_mouse_up_or_leave(e, false);
    }
});

// touch events
gallery_slider_external.addEventListener("touchstart", (e) => {
    [...e.changedTouches].forEach((touch) => {
        slider_on_mouse_or_touch_down(touch, true);
    });
});

gallery_slider_external.addEventListener("touchmove", (e) => {
    [...e.changedTouches].forEach((touch) => {
        slider_on_mouse_or_touch_move(touch, true);
    });
});

gallery_slider_external.addEventListener("touchend", (e) => {
    [...e.changedTouches].forEach((touch) => {
        slider_on_mouse_up_or_leave(touch, true);
    });
});

// slider dots buttons connections
// initialize slider dots buttons
gallery_slider_dots_btns = document.getElementById("product_gallery_dots_btns_parent");
galley_slider_dot_button = document.getElementsByClassName("product_gallery_slider_dot_btn")
for (let i = 0; i < max_num_of_image_items_in_slider_product_gallery; i++) {
    if(i==0) {
        gallery_slider_dots_btns.innerHTML += `
        <span class="product_gallery_slider_dot_btn slider-btn-dots active-slider-btn-dots" onclick="change_gallery_image_btn(${i})"></span>
        `;
    } else {
        gallery_slider_dots_btns.innerHTML += `
        <span class="product_gallery_slider_dot_btn slider-btn-dots" onclick="change_gallery_image_btn(${i})"></span>
        `;
    }
}

// creating the dots buttons slider change function
function change_gallery_image_btn(index, call_from_other_function=false,gallery_slider_counter_old=0) {
    if(index < max_num_of_image_items_in_slider_product_gallery && index >= 0) {
        // when slider change by touch or mouse movements
        if(call_from_other_function) {
            galley_slider_dot_button[gallery_slider_counter_old].classList.remove("active-slider-btn-dots");
            galley_slider_dot_button[index].classList.add("active-slider-btn-dots");
            slider_return_to_normal(100*gallery_slider_percentage_of_transform,gallery_slider, gallery_slider_counter);
        // when slider change using dot buttons
        } else {
            galley_slider_dot_button[gallery_slider_counter].classList.remove("active-slider-btn-dots");
            gallery_slider_counter = index;
            galley_slider_dot_button[gallery_slider_counter].classList.add("active-slider-btn-dots");
            slider_return_to_normal(100*gallery_slider_percentage_of_transform,gallery_slider, gallery_slider_counter);
        }
        // sychronize between the mouse/touch events position x and change gallery image btn
        gallery_slider_position_x_start_and_moving = parseInt(gallery_slider_counter*(gallery_slider_percentage_of_transform*gallery_slider.clientWidth));
        
        
    }
}

// Change select box border color on change
function change_select_box_border_on_change(){
    document.getElementsByClassName("product-select-box")[0].classList.add("border-black-solid-bold");
}

// change select box on clear btn clicked
function change_select_box_on_clear_btn_clicked() {
    document.getElementsByClassName("product-select-box")[0].classList.remove("border-black-solid-bold");
    document.getElementsByClassName("product-format-option")[0].selected="selected";
}

// Increment and decrement the number input based on buttons clicked
function increment_decrement_based_on_clicked(add) {

    var get_the_number_input = document.getElementById("product-quantity-number-input");
    var value = parseInt(get_the_number_input.value);
    if (add){
        get_the_number_input.value = value + 1;
    } else {
        if(value - 1 < 0) get_the_number_input.value = 0;
        else get_the_number_input.value = value - 1;
    }
    
}

// Change product media on list button clicked
function set_all_product_media_none_except(index, product_media_section_id) {
    var list_product_media_sections_ids = ["product-description-id", "product-detail-table-id", "product-reviews-id", "product-media-id"];
    list_product_media_sections_ids.forEach(function(id) {
        if(product_media_section_id!=id) {
            document.getElementById(id).classList.remove("display-none");
            document.getElementById(id).classList.add("display-none");
        } else {
            document.getElementById(id).classList.remove("display-none");
        }
    });
    for(i = 0; i < 4; i++) {
        if(i!=index) document.getElementsByClassName("product-media-btn")[i].classList.remove("product-media-btn-active");
        else document.getElementsByClassName("product-media-btn")[i].classList.add("product-media-btn-active")
    }
}



// Stars as input
// function set_star_fill_for_element(element, element_num)
function hover_on_star(element) {
    var element_num = parseInt(element.id[10]);
    for(var i = 1; i <= element_num; i++) {
        document.getElementById("rate-star-" + i).innerHTML = `
        <svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 24 24"><path fill="currentColor" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="m8.587 8.236l2.598-5.232a.911.911 0 0 1 1.63 0l2.598 5.232l5.808.844a.902.902 0 0 1 .503 1.542l-4.202 4.07l.992 5.75c.127.738-.653 1.3-1.32.952L12 18.678l-5.195 2.716c-.666.349-1.446-.214-1.319-.953l.992-5.75l-4.202-4.07a.902.902 0 0 1 .503-1.54z"/></svg>
        `;
        
    }
    for(var i = element_num+1; i <= 5; i++) {
        document.getElementById("rate-star-" + i).innerHTML = `
                 <svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="m8.587 8.236l2.598-5.232a.911.911 0 0 1 1.63 0l2.598 5.232l5.808.844a.902.902 0 0 1 .503 1.542l-4.202 4.07l.992 5.75c.127.738-.653 1.3-1.32.952L12 18.678l-5.195 2.716c-.666.349-1.446-.214-1.319-.953l.992-5.75l-4.202-4.07a.902.902 0 0 1 .503-1.54z"/></svg>  
            `;
    }
    document.getElementById("rate-number-input").value = element_num;

    
}

// related products slider code
// slider variables
let max_num_of_related_products_slider_elements = document.querySelectorAll(".related-products-slider-card").length;
let related_products_slider = document.getElementsByClassName("related-products-slider-internal-frame")[0];
let related_products_slider_external = document.getElementsByClassName("related-product-slider-external-frame")[0];
let related_products_slider_counter = 0;
let related_products_slider_click_start_here = 0;
let related_products_slider_click_stop_here = 0;
let related_products_slider_how_many_slider_item_to_move = 0;
let related_products_slider_position_x_start_and_moving  = 0;
let related_products_slider_position_x_stop_to_move = 0
let related_products_slider_mouse_pressed = false;
let related_products_slider_percentage_of_moving = 0.2;
let related_products_slider_percentage_of_transform = 0.2;

function reset_related_products_slider_variable(){
    related_products_slider_counter = 0;
    related_products_slider_click_start_here = 0;
    related_products_slider_click_stop_here = 0;
    related_products_slider_how_many_slider_item_to_move = 0;
    related_products_slider_position_x_start_and_moving  = 0;
    related_products_slider_position_x_stop_to_move = 0;
    related_products_slider_mouse_pressed = false;
    related_products_slider_percentage_of_moving = 0.2;
    related_products_slider_percentage_of_transform = 0.2;
}

function related_products_slider_on_mouse_or_touch_down(event, touch) {
    related_products_slider_mouse_pressed = true;
    if(touch){
        related_products_slider_click_start_here = event.clientX;
        related_products_slider_position_x_stop_to_move = event.clientX + related_products_slider_position_x_start_and_moving;
    } else {
        related_products_slider_click_start_here = event.pageX;
        related_products_slider_position_x_stop_to_move = event.pageX + related_products_slider_position_x_start_and_moving;
    }
    
}

function related_products_slider_on_mouse_or_touch_move(event, touch){
    if(related_products_slider_mouse_pressed) {
        related_products_slider.classList.add("pointer-event-none");
        related_products_slider.classList.remove("transition-03s");
        if(touch) {
            related_products_slider_position_x_start_and_moving = event.pageX - related_products_slider_position_x_stop_to_move;
        } else {
            related_products_slider_position_x_start_and_moving = event.clientX - related_products_slider_position_x_stop_to_move;
        }
        related_products_slider.style.transform = "translateX(" + related_products_slider_position_x_start_and_moving + "px)";
    }
}



function related_products_slider_on_mouse_up_or_leave(event, touch) {
    related_products_slider_mouse_pressed = false;
    related_products_slider.classList.add("transition-03s");
    if(touch) {
        related_products_slider_click_stop_here = event.pageX;
    } else {
        related_products_slider_click_stop_here = event.clientX;
    }
    
    related_products_slider_how_many_slider_item_to_move = parseInt((related_products_slider_click_stop_here - related_products_slider_click_start_here)/(related_products_slider_percentage_of_moving*related_products_slider.clientWidth));
    if(related_products_slider_how_many_slider_item_to_move < 0){
        if(related_products_slider_counter + Math.abs(related_products_slider_how_many_slider_item_to_move) < max_num_of_related_products_slider_elements) {
            related_products_slider_counter+= Math.abs(related_products_slider_how_many_slider_item_to_move);
            slider_return_to_normal(100*related_products_slider_percentage_of_transform, related_products_slider, related_products_slider_counter);
            related_products_slider_position_x_start_and_moving = parseInt(related_products_slider_counter*(related_products_slider_percentage_of_transform*related_products_slider.clientWidth));
        } else {
            slider_return_to_normal(100*related_products_slider_percentage_of_transform, related_products_slider, related_products_slider_counter);
            related_products_slider_position_x_start_and_moving = parseInt(related_products_slider_counter*(related_products_slider_percentage_of_transform*related_products_slider.clientWidth));
        }
    } else if(related_products_slider_how_many_slider_item_to_move > 0) {
        if (related_products_slider_counter - related_products_slider_how_many_slider_item_to_move >=0) {
            related_products_slider_counter -= Math.abs(related_products_slider_how_many_slider_item_to_move);
            slider_return_to_normal(100*related_products_slider_percentage_of_transform, related_products_slider, related_products_slider_counter);
            related_products_slider_position_x_start_and_moving = parseInt(related_products_slider_counter*(related_products_slider_percentage_of_transform*related_products_slider.clientWidth));
        } else {
            slider_return_to_normal(100*related_products_slider_percentage_of_transform, related_products_slider, related_products_slider_counter);
            related_products_slider_position_x_start_and_moving = parseInt(related_products_slider_counter*(related_products_slider_percentage_of_transform*related_products_slider.clientWidth));
        }
    } else {
        slider_return_to_normal(100*related_products_slider_percentage_of_transform, related_products_slider, related_products_slider_counter);
        related_products_slider_position_x_start_and_moving = parseInt(related_products_slider_counter*(related_products_slider_percentage_of_transform*related_products_slider.clientWidth));
    }
}

// mouse events 
related_products_slider_external.addEventListener("mousedown", related_products_slider_on_mouse_or_touch_down, false);

related_products_slider_external.addEventListener("mousemove", related_products_slider_on_mouse_or_touch_move, false);

related_products_slider_external.addEventListener("mouseup", function(e) {
    related_products_slider_on_mouse_up_or_leave(e, false);
    related_products_slider.classList.remove("pointer-event-none");
});
related_products_slider_external.addEventListener("mouseleave", function(e) {
    if (related_products_slider_mouse_pressed){
        related_products_slider_on_mouse_up_or_leave(e, false);
    }
});

// touch events
related_products_slider_external.addEventListener("touchstart", (e) => {
    [...e.changedTouches].forEach((touch) => {
        related_products_slider_on_mouse_or_touch_down(touch, true);
    });
});

related_products_slider_external.addEventListener("touchmove", (e) => {
    [...e.changedTouches].forEach((touch) => {
        related_products_slider_on_mouse_or_touch_move(touch, true);
    });
});

related_products_slider_external.addEventListener("touchend", (e) => {
    [...e.changedTouches].forEach((touch) => {
        related_products_slider_on_mouse_up_or_leave(touch, true);
    });
});
// related slider btn left right
function move_related_products_slider_on_left_right_btb_clicked(left=false) {
    if(left) {
        if (related_products_slider_counter + 1 < max_num_of_related_products_slider_elements) {
            related_products_slider_counter+= 1;
            slider_return_to_normal(100*related_products_slider_percentage_of_transform, related_products_slider, related_products_slider_counter);
        }
    } else {
        if (related_products_slider_counter - 1 >= 0) {
            related_products_slider_counter-= 1;
            slider_return_to_normal(100*related_products_slider_percentage_of_transform, related_products_slider, related_products_slider_counter);
        }
        
    }
    related_products_slider_position_x_start_and_moving = parseInt(related_products_slider_counter*(related_products_slider_percentage_of_transform*related_products_slider.clientWidth));
}

// window load event
window.addEventListener("load", function(){
    reset_related_products_slider_variable();
    reset_slider_var();
    if (this.innerWidth > 1300) {
        max_num_of_related_products_slider_elements = document.querySelectorAll(".related-products-slider-card").length - 4;
        related_products_slider_percentage_of_moving = 1.0 / 5.0;
        related_products_slider_percentage_of_transform = 1.0 / 5.0;
    } else if (this.innerWidth < 1300 && this.innerWidth >= 1000) {
        max_num_of_related_products_slider_elements = document.querySelectorAll(".related-products-slider-card").length - 3;
        related_products_slider_percentage_of_moving = 1.0 / 4.0;
        related_products_slider_percentage_of_transform = 1.0 / 4.0;
    } else if (this.innerWidth < 1000 && this.innerWidth >= 900) {
        max_num_of_related_products_slider_elements = document.querySelectorAll(".related-products-slider-card").length - 2;
        related_products_slider_percentage_of_moving = 1.0 / 3.0;
        related_products_slider_percentage_of_transform = 1.0 / 3.0;
    } else if (this.innerWidth < 900 && this.innerWidth >= 600) {
        max_num_of_related_products_slider_elements = document.querySelectorAll(".related-products-slider-card").length - 1;
        related_products_slider_percentage_of_moving = 1.0 / 2.0;
        related_products_slider_percentage_of_transform = 1.0 / 2.0;
    } else {
        max_num_of_related_products_slider_elements = document.querySelectorAll(".related-products-slider-card").length;
        related_products_slider_percentage_of_moving = 0.5;
        related_products_slider_percentage_of_transform = 1.0;
    }
    if (max_num_of_related_products_slider_elements - related_products_slider_counter <= 0) {
        related_products_slider_counter -=1;
    }
    slider_return_to_normal(100*related_products_slider_percentage_of_transform, related_products_slider, related_products_slider_counter);
    related_products_slider_position_x_start_and_moving = parseInt(related_products_slider_counter*(related_products_slider_percentage_of_transform*related_products_slider.clientWidth));
});

// window resize event
window.addEventListener("resize", function() {
    if (this.innerWidth > 1300) {
        max_num_of_related_products_slider_elements = document.querySelectorAll(".related-products-slider-card").length - 4;
        related_products_slider_percentage_of_moving = 1.0 / 5.0;
        related_products_slider_percentage_of_transform = 1.0 / 5.0;
    } else if (this.innerWidth < 1300 && this.innerWidth >= 1000) {
        max_num_of_related_products_slider_elements = document.querySelectorAll(".related-products-slider-card").length - 3;
        related_products_slider_percentage_of_moving = 1.0 / 4.0;
        related_products_slider_percentage_of_transform = 1.0 / 4.0;
    } else if (this.innerWidth < 1000 && this.innerWidth >= 900) {
        max_num_of_related_products_slider_elements = document.querySelectorAll(".related-products-slider-card").length - 2;
        related_products_slider_percentage_of_moving = 1.0 / 3.0;
        related_products_slider_percentage_of_transform = 1.0 / 3.0;
    } else if (this.innerWidth < 900 && this.innerWidth >= 600) {
        max_num_of_related_products_slider_elements = document.querySelectorAll(".related-products-slider-card").length - 1;
        related_products_slider_percentage_of_moving = 1.0 / 2.0;
        related_products_slider_percentage_of_transform = 1.0 / 2.0;
    } else {

        max_num_of_related_products_slider_elements = document.querySelectorAll(".related-products-slider-card").length;
        related_products_slider_percentage_of_moving = 0.5;
        related_products_slider_percentage_of_transform = 1.0;
    }
    if (max_num_of_related_products_slider_elements - related_products_slider_counter <= 0) {
        related_products_slider_counter -=1;
    }
    slider_return_to_normal(100*related_products_slider_percentage_of_transform, related_products_slider, related_products_slider_counter);
    related_products_slider_position_x_start_and_moving = parseInt(related_products_slider_counter*(related_products_slider_percentage_of_transform*related_products_slider.clientWidth));
});








