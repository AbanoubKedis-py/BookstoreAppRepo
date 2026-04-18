// Best Of The Week Slider

let max_best_of_week_counter = document.querySelectorAll(".best-of-the-weak-slider-item").length - 1; // Here stores the max number of child elements inside the slider parent element 
let max_dots_btns_best_of_week_counter = document.querySelectorAll(".best-of-the-weak-slider-btn").length - 1; // Here stores the max number of child elements inside the slider dots btns parent element 
var best_of_week_slider_btns_dots = document.getElementById("best-of-the-weak-slider-btn-last"); // Here store the last child element using id
let window_resized = false; // Here stores the state of window resizing, and by default it's state is false
let best_of_week_slider = document.getElementsByClassName("best-of-the-weak-slider-internal-frame")[0]; // Here stores the slider internal frame element
let best_of_week_slider_external = document.getElementsByClassName("best-of-the-weak-slider-external-frame")[0]; // Here stores the slider external frame element
let best_of_week_slider_item = document.getElementsByClassName("best-of-the-weak-slider-item"); // Here store the slider items element
let best_of_week_slider_btns = document.getElementsByClassName("best-of-the-weak-slider-btn"); // Here stores the slider dot btn
let best_of_week_slider_counter = 0; // Here stores the current slider counter value
let best_of_week_slider_click_start_here = 0; // Here stores the (x)px of the mouse index when the mouse will be clicked
let best_of_week_slider_click_stop_here = 0; // Here stores the (x)px of the mouse index when the mouse will be released
let best_of_week_slider_how_many_slider_item_to_move = 0;
let best_of_week_slider_position_x_start_and_moving = 0; // Here stores the (x)px value of the mouse index when clicked and start to move
let best_of_week_slider_position_x_stop_to_move = 0; // Here stores the (x)px value of the mouse index is released and stop moving
let best_of_week_slider_mouse_pressed = false; // Here store the state of the mouse
let best_of_week_slider_percentage_of_moving = 0.5;

// Adding an event listener called "resize". This event will trigger the window resize
window.addEventListener("resize", function (){
  /*
  This function will be executed when the event trigger
  The main point of this function is to add new slider dot btn when the size of the window is smaller than 1360px.
  It creates a new span element with class "best-of-the-weak-slider-btn" and add it after the last child of the element with id "best-of-the-weak-slider-btn-last".
  The new element added will be removed if the size of the window return to the size of desktop
  */
  // This condition will work when the window size is smaller than 1360px, the other part of the condition which is the window_resized != true this prevent the over adding elements
  if (window.innerWidth < 1356) {
    if (!window_resized) {
      window_resized = true;
      best_of_week_slider_btns_dots.insertAdjacentHTML("afterend",`<span class="best-of-the-weak-slider-btn slider-btn-dots" onclick="best_of_week_slider_to_move_using_dots_btns(${max_best_of_week_counter-1});" id="best-of-the-weak-slider-btn-last-added"></span>`);
    }
    
  } else {
    // This condition will work when the window size return to the size of desktop, the other part of the condition which is the window_resized == true this prevent the over removing elements
    if(window_resized) {
      window_resized = false;
      this.document.getElementById("best-of-the-weak-slider-btn-last-added").remove();
    }
    
  }

  // Rest and update all the best_of_week_slider variables when the window is resized
  best_of_week_slider_btns[best_of_week_slider_counter].classList.remove("active-slider-btn-dots");  
  best_of_week_slider_counter = 0;
  best_of_week_slider_click_start_here = 0;
  best_of_week_slider_click_stop_here = 0;
  best_of_week_slider_position_x_start_and_moving = 0;
  best_of_week_slider_position_x_stop_to_move = 0;
  best_of_week_slider_mouse_pressed = false;
  max_dots_btns_best_of_week_counter = document.querySelectorAll(".best-of-the-weak-slider-btn").length - 1;
  max_best_of_week_counter = document.querySelectorAll(".best-of-the-weak-slider-item").length - 1;
  best_of_week_slider_btns[best_of_week_slider_counter].classList.add("active-slider-btn-dots");

  best_of_week_slider_return_to_normal(best_of_week_slider_percentage_of_moving*100);
});

// On load function for best of the week slider section
function best_of_week_on_load() {

  // Rest and update all the best_of_week_slider variables when the window is resized
  best_of_week_slider_btns[best_of_week_slider_counter].classList.remove("active-slider-btn-dots");
  best_of_week_slider_counter = 0;
  best_of_week_slider_click_start_here = 0;
  best_of_week_slider_click_stop_here = 0;
  best_of_week_slider_position_x_start_and_moving = 0;
  best_of_week_slider_position_x_stop_to_move = 0;
  best_of_week_slider_mouse_pressed = false;
  max_dots_btns_best_of_week_counter = document.querySelectorAll(".best-of-the-weak-slider-btn").length - 1;
  max_best_of_week_counter = document.querySelectorAll(".best-of-the-weak-slider-item").length - 1;
  best_of_week_slider_btns[best_of_week_slider_counter].classList.add("active-slider-btn-dots");

  if (window.innerWidth < 1360) {
    best_of_week_slider_percentage_of_moving = 1;
    max_best_of_week_counter++;
  } else {
    best_of_week_slider_percentage_of_moving = 0.5;
  }

   /*
  This function will be executed when the event trigger
  The main point of this function is to add new slider dot btn when the size of the window is smaller than 1360px.
  It creates a new span element with class "best-of-the-weak-slider-btn" and add it after the last child of the element with id "best-of-the-weak-slider-btn-last".
  The new element added will be removed if the size of the window return to the size of desktop
  */
  // This condition will work when the window size is smaller than 1360px, the other part of the condition which is the window_resized != true this prevent the over adding elements
  if (window.innerWidth < 1356) {
    if (!window_resized) {
      window_resized = true;
      best_of_week_slider_btns_dots.insertAdjacentHTML("afterend",`<span class="best-of-the-weak-slider-btn slider-btn-dots" onclick="best_of_week_slider_to_move_using_dots_btns(${max_best_of_week_counter-1});" id="best-of-the-weak-slider-btn-last-added"></span>`);
    }
    
  } else {
    // This condition will work when the window size return to the size of desktop, the other part of the condition which is the window_resized == true this prevent the over removing elements
    if(window_resized) {
      window_resized = false;
      this.document.getElementById("best-of-the-weak-slider-btn-last-added").remove();
    }
    
  }

  best_of_week_slider_return_to_normal(best_of_week_slider_percentage_of_moving*100);
}

window.onload = best_of_week_on_load();

// This event trigger when the mouse is clicked over the element best-of-the-weak-slider-internal-frame
best_of_week_slider_external.addEventListener("mousedown", function(e){
  best_of_week_slider_mouse_pressed = true;
  best_of_week_slider_click_start_here = e.clientX;
  best_of_week_slider_position_x_stop_to_move = e.clientX + best_of_week_slider_position_x_start_and_moving;
});

// This event trigger when the mouse is moving over the element best-of-the-weak-slider-internal-frame
best_of_week_slider_external.addEventListener("mousemove", function(e){
  if(best_of_week_slider_mouse_pressed) {
    best_of_week_slider.classList.add("pointer-event-none");
    best_of_week_slider.classList.remove("transition-03s");
    best_of_week_slider_position_x_start_and_moving = e.clientX - best_of_week_slider_position_x_stop_to_move;
    best_of_week_slider.style.transform = "translateX(" + best_of_week_slider_position_x_start_and_moving + "px)";
  }
});

function best_of_week_slider_return_to_normal(percent = 50) {
  best_of_week_slider.style.transform = "translateX(-" + best_of_week_slider_counter*percent + "%)";
}

function best_of_week_slider_but_shadow_on_lift_right() {
    best_of_week_slider_item[best_of_week_slider_counter].classList.remove("shadow-right");
    best_of_week_slider_item[best_of_week_slider_counter].classList.add("shadow-left");

    best_of_week_slider_item[best_of_week_slider_counter + 1].classList.remove("shadow-left");
    best_of_week_slider_item[best_of_week_slider_counter + 1].classList.add("shadow-right");
  
}

// Best of week slider will move using mouse and touch
// This event trigger when the mouse is released over the element best-of-the-weak-slider-internal-frame
best_of_week_slider_external.addEventListener("mouseup", function(e){
  best_of_week_slider_mouse_pressed = false;
  best_of_week_slider.classList.add("transition-03s");
  best_of_week_slider.classList.remove("pointer-event-none");
  best_of_week_slider_click_stop_here = e.clientX;
  best_of_week_slider_how_many_slider_item_to_move = parseInt((best_of_week_slider_click_stop_here - best_of_week_slider_click_start_here)/(0.5*best_of_week_slider.clientWidth));

  if(best_of_week_slider_how_many_slider_item_to_move < 0) {
    if (best_of_week_slider_counter + Math.abs(best_of_week_slider_how_many_slider_item_to_move) < max_best_of_week_counter) {
      best_of_week_slider_btns[best_of_week_slider_counter].classList.remove("active-slider-btn-dots");
      best_of_week_slider_counter += Math.abs(best_of_week_slider_how_many_slider_item_to_move);
      best_of_week_slider_btns[best_of_week_slider_counter].classList.add("active-slider-btn-dots");
      best_of_week_slider_but_shadow_on_lift_right();
      best_of_week_slider_return_to_normal();
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(0.5*best_of_week_slider.clientWidth));
    } else {
      best_of_week_slider_return_to_normal();
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(0.5*best_of_week_slider.clientWidth));
    }
    
  } else if(best_of_week_slider_how_many_slider_item_to_move > 0) {
    if (best_of_week_slider_counter - best_of_week_slider_how_many_slider_item_to_move >= 0) {
      best_of_week_slider_btns[best_of_week_slider_counter].classList.remove("active-slider-btn-dots");
      best_of_week_slider_counter -= best_of_week_slider_how_many_slider_item_to_move;
      best_of_week_slider_btns[best_of_week_slider_counter].classList.add("active-slider-btn-dots");
      best_of_week_slider_but_shadow_on_lift_right();
      best_of_week_slider_return_to_normal();
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(0.5*best_of_week_slider.clientWidth));
    } else {
      best_of_week_slider_return_to_normal();
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(0.5*best_of_week_slider.clientWidth));
    }
  } else {
    best_of_week_slider_return_to_normal();
    best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(0.5*best_of_week_slider.clientWidth));
  }

});

best_of_week_slider_external.addEventListener("mouseleave", function(e){
  if(best_of_week_slider_mouse_pressed) {
    best_of_week_slider_mouse_pressed = false;
  best_of_week_slider.classList.add("transition-03s");
  best_of_week_slider.classList.remove("pointer-event-none");
  best_of_week_slider_click_stop_here = e.clientX;
    best_of_week_slider_how_many_slider_item_to_move = parseInt((best_of_week_slider_click_stop_here - best_of_week_slider_click_start_here)/(0.5*best_of_week_slider.clientWidth));
    if(best_of_week_slider_how_many_slider_item_to_move < 0) {
      if (best_of_week_slider_counter + Math.abs(best_of_week_slider_how_many_slider_item_to_move) < max_best_of_week_counter) {
        best_of_week_slider_btns[best_of_week_slider_counter].classList.remove("active-slider-btn-dots");
        best_of_week_slider_counter += Math.abs(best_of_week_slider_how_many_slider_item_to_move);
        best_of_week_slider_btns[best_of_week_slider_counter].classList.add("active-slider-btn-dots");
        best_of_week_slider_but_shadow_on_lift_right();
        best_of_week_slider_return_to_normal();
        best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(0.5*best_of_week_slider.clientWidth));
      } else {
        best_of_week_slider_return_to_normal();
        best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(0.5*best_of_week_slider.clientWidth));
      }
      
    } else if(best_of_week_slider_how_many_slider_item_to_move > 0) {
      if (best_of_week_slider_counter - best_of_week_slider_how_many_slider_item_to_move >= 0) {
        best_of_week_slider_btns[best_of_week_slider_counter].classList.remove("active-slider-btn-dots");
        best_of_week_slider_counter -= best_of_week_slider_how_many_slider_item_to_move;
        best_of_week_slider_btns[best_of_week_slider_counter].classList.add("active-slider-btn-dots");
        best_of_week_slider_but_shadow_on_lift_right();
        best_of_week_slider_return_to_normal();
        best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(0.5*best_of_week_slider.clientWidth));
      } else {
        best_of_week_slider_return_to_normal();
        best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(0.5*best_of_week_slider.clientWidth));
      }
    } else {
      best_of_week_slider_return_to_normal();
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(0.5*best_of_week_slider.clientWidth));
    }
  }
});


// Best of the week slider motion in touch screen
// This event trigger when the screen is touched over the element best-of-the-weak-slider-internal-frame
best_of_week_slider.addEventListener("touchstart", (e) =>{
  best_of_week_slider_mouse_pressed = true;
  [...e.changedTouches].forEach((touch) => {
    best_of_week_slider_click_start_here = touch.pageX;
    best_of_week_slider_position_x_stop_to_move = touch.pageX + best_of_week_slider_position_x_start_and_moving;
  });
  
});

// This event trigger when touch is moving over the element best-of-the-weak-slider-internal-frame
best_of_week_slider.addEventListener("touchmove", (e) =>{
  if(best_of_week_slider_mouse_pressed) {
    best_of_week_slider.classList.add("pointer-event-none");
    best_of_week_slider.classList.remove("transition-03s");
    [...e.changedTouches].forEach((touch) => {
      best_of_week_slider_position_x_start_and_moving = touch.pageX  - best_of_week_slider_position_x_stop_to_move;
    });
    best_of_week_slider.style.transform = "translateX(" + best_of_week_slider_position_x_start_and_moving + "px)";
  }
});

function best_of_week_slider_return_to_normal(percent = 50) {
  best_of_week_slider.style.transform = "translateX(-" + best_of_week_slider_counter*percent + "%)";
}

// Best of week slider will move using mouse of touch
// This event trigger when the touch is stop over the element best-of-the-weak-slider-internal-frame
best_of_week_slider.addEventListener("touchend", (e) =>{
  best_of_week_slider_mouse_pressed = false;
  best_of_week_slider.classList.add("transition-03s");
  best_of_week_slider.classList.remove("pointer-event-none");
  [...e.changedTouches].forEach((touch) => {
    best_of_week_slider_click_stop_here = touch.pageX;
  });
  best_of_week_slider_how_many_slider_item_to_move = parseInt((best_of_week_slider_click_stop_here - best_of_week_slider_click_start_here)/(0.5*best_of_week_slider.clientWidth));
  if(best_of_week_slider_how_many_slider_item_to_move < 0) {
    if (best_of_week_slider_counter + Math.abs(best_of_week_slider_how_many_slider_item_to_move) < max_best_of_week_counter) {
      best_of_week_slider_btns[best_of_week_slider_counter].classList.remove("active-slider-btn-dots");
      best_of_week_slider_counter += Math.abs(best_of_week_slider_how_many_slider_item_to_move);
      best_of_week_slider_btns[best_of_week_slider_counter].classList.add("active-slider-btn-dots");
      best_of_week_slider_return_to_normal(best_of_week_slider_percentage_of_moving*100);
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(best_of_week_slider_percentage_of_moving*best_of_week_slider.clientWidth));
    } else {
      best_of_week_slider_return_to_normal(best_of_week_slider_percentage_of_moving*100);
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(best_of_week_slider_percentage_of_moving*best_of_week_slider.clientWidth));
    }
    
  } else if(best_of_week_slider_how_many_slider_item_to_move > 0) {
    if (best_of_week_slider_counter - best_of_week_slider_how_many_slider_item_to_move >= 0) {
      best_of_week_slider_btns[best_of_week_slider_counter].classList.remove("active-slider-btn-dots");
      best_of_week_slider_counter -= best_of_week_slider_how_many_slider_item_to_move;
      best_of_week_slider_btns[best_of_week_slider_counter].classList.add("active-slider-btn-dots");
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(best_of_week_slider_percentage_of_moving*best_of_week_slider.clientWidth));
      best_of_week_slider_return_to_normal(best_of_week_slider_percentage_of_moving*100);
    } else {
      best_of_week_slider_return_to_normal(best_of_week_slider_percentage_of_moving*100);
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(best_of_week_slider_percentage_of_moving*best_of_week_slider.clientWidth));
    }
  } else {
    best_of_week_slider_return_to_normal(best_of_week_slider_percentage_of_moving*100);
    best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(best_of_week_slider_percentage_of_moving*best_of_week_slider.clientWidth));
  }

});

// Best of the week slider motions using buttons
// Using Left right buttons
function best_of_week_slider_to_move_using_LR_btns(left=true) {
  if(left) {
    if (best_of_week_slider_counter + 1 < max_best_of_week_counter) {
      best_of_week_slider_btns[best_of_week_slider_counter].classList.remove("active-slider-btn-dots");
      best_of_week_slider_counter++;
      best_of_week_slider_btns[best_of_week_slider_counter].classList.add("active-slider-btn-dots");
      if(window.innerWidth > 1360) {
        best_of_week_slider_but_shadow_on_lift_right();
      }
      best_of_week_slider_return_to_normal(best_of_week_slider_percentage_of_moving*100);
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(best_of_week_slider_percentage_of_moving*best_of_week_slider.clientWidth));
    }
  } else {
    if (best_of_week_slider_counter - 1 >= 0) {
      best_of_week_slider_btns[best_of_week_slider_counter].classList.remove("active-slider-btn-dots");
      best_of_week_slider_counter--;
      best_of_week_slider_btns[best_of_week_slider_counter].classList.add("active-slider-btn-dots");
      if(window.innerWidth > 1360) {
        best_of_week_slider_but_shadow_on_lift_right();
      }
      best_of_week_slider_return_to_normal(best_of_week_slider_percentage_of_moving*100);
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(best_of_week_slider_percentage_of_moving*best_of_week_slider.clientWidth));
    }
  }
}

function best_of_week_slider_to_move_using_dots_btns(index=0) {
  if(index > best_of_week_slider_counter) {
      best_of_week_slider_btns[best_of_week_slider_counter].classList.remove("active-slider-btn-dots");
      best_of_week_slider_counter = index;
      best_of_week_slider_btns[best_of_week_slider_counter].classList.add("active-slider-btn-dots");
      if(window.innerWidth > 1360) {
        best_of_week_slider_but_shadow_on_lift_right();
      }
      best_of_week_slider_return_to_normal(best_of_week_slider_percentage_of_moving*100);
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(best_of_week_slider_percentage_of_moving*best_of_week_slider.clientWidth));
  } else {
      best_of_week_slider_btns[best_of_week_slider_counter].classList.remove("active-slider-btn-dots");
      best_of_week_slider_counter = index;
      best_of_week_slider_btns[best_of_week_slider_counter].classList.add("active-slider-btn-dots");
      if(window.innerWidth > 1360) {
        best_of_week_slider_but_shadow_on_lift_right();
      }
      best_of_week_slider_return_to_normal(best_of_week_slider_percentage_of_moving*100);
      best_of_week_slider_position_x_start_and_moving = parseInt(best_of_week_slider_counter*(best_of_week_slider_percentage_of_moving*best_of_week_slider.clientWidth));
  }
}