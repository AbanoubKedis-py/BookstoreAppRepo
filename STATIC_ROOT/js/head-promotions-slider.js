let slider_count_moves = 0;
let click_start_here_x = 0;
let click_stop_here_x = 0;
let start_position_x = 0;
let position_x_subtract = 0;
let is_mouse_pressed = false;
let sub_click_start_click_stop;
let set_time_out_duration = 500;
let grater_than_third_screen_with = 0;
let slider_item = document.getElementsByClassName("slider-item");
let slider_row = document.getElementById("slider-row");
let max_slider_items =document.querySelectorAll("#slider-row .slider-item").length - 1;
let slider_btns_dots = document.getElementsByClassName("slider-btn");

function window_onload2() {
  slider_count_moves = 0;
  click_start_here_x = 0;
  click_stop_here_x = 0;
  start_position_x = 0;
  position_x_subtract = 0;
  is_mouse_pressed = false;
  sub_click_start_click_stop;
  set_time_out_duration = 500;
  grater_than_third_screen_with = 0;
  slider_item = document.getElementsByClassName("slider-item");
  slider_row = document.getElementById("slider-row");
  max_slider_items =document.querySelectorAll("#slider-row .slider-item").length - 1;
  slider_btns_dots = document.getElementsByClassName("slider-btn");
}

window.onload = window_onload2();

function from_right_to_left_fill(index = null) {
  if (index != null) {
    slider_item[slider_count_moves].classList.add("display-none");
    slider_btns_dots[slider_count_moves].classList.remove("active-slider-btn-dots");
    slider_count_moves = index;
    slider_item[slider_count_moves].classList.add("transition-variable");
    slider_item[slider_count_moves].style.transform = "translateX(0%)";
    slider_item[slider_count_moves].classList.remove("display-none");
    slider_btns_dots[slider_count_moves].classList.add("active-slider-btn-dots");
    position_x_subtract = 0;
    start_position_x = 0;
  } else {
    slider_item[slider_count_moves].classList.add("display-none");
    slider_btns_dots[slider_count_moves].classList.remove("active-slider-btn-dots");
    slider_count_moves++;
    slider_item[slider_count_moves].classList.add("transition-variable");
    slider_item[slider_count_moves].style.transform = "translateX(0%)";
    slider_item[slider_count_moves].classList.remove("display-none");
    slider_btns_dots[slider_count_moves].classList.add("active-slider-btn-dots");
    position_x_subtract = 0;
    start_position_x = 0;
  }
}

function from_left_to_right_fill(index = null) {
  if (index != null) {
    slider_item[slider_count_moves].classList.add("display-none");
    slider_btns_dots[slider_count_moves].classList.remove("active-slider-btn-dots");
    slider_count_moves = index;
    slider_item[slider_count_moves].classList.add("transition-variable");
    slider_item[slider_count_moves].style.transform = "translateX(0%)";
    slider_item[slider_count_moves].classList.remove("display-none");
    slider_btns_dots[slider_count_moves].classList.add("active-slider-btn-dots");
    position_x_subtract = 0;
    start_position_x = 0;
  } else {
    slider_item[slider_count_moves].classList.add("display-none");
    slider_btns_dots[slider_count_moves].classList.remove("active-slider-btn-dots");
    slider_count_moves--;
    slider_item[slider_count_moves].classList.add("transition-variable");
    slider_item[slider_count_moves].style.transform = "translateX(0%)";
    slider_item[slider_count_moves].classList.remove("display-none");
    slider_btns_dots[slider_count_moves].classList.add("active-slider-btn-dots");
    position_x_subtract = 0;
    start_position_x = 0;
  }
}

function from_right_to_left(index = null) {
  if (index == null ){
    slider_item[slider_count_moves].classList.add("transition-variable");
  slider_item[slider_count_moves].style.transform = "translateX(-100%)";
  setTimeout(from_right_to_left_fill, set_time_out_duration);
  } else {
    slider_item[slider_count_moves].classList.add("transition-variable");
  slider_item[slider_count_moves].style.transform = "translateX(-100%)";
  setTimeout(from_right_to_left_fill, set_time_out_duration, index);
  }
  
}

function form_left_to_right(index = null) {
  if (index == null ){
    slider_item[slider_count_moves].classList.add("transition-variable");
  slider_item[slider_count_moves].style.transform = "translateX(100%)";
  setTimeout(from_left_to_right_fill, set_time_out_duration);
  } else {
    slider_item[slider_count_moves].classList.add("transition-variable");
  slider_item[slider_count_moves].style.transform = "translateX(100%)";
  setTimeout(from_left_to_right_fill, set_time_out_duration, index);
  }
}

function return_to_normal_position() {
  slider_item[slider_count_moves].classList.add("transition-variable");
  slider_item[slider_count_moves].style.transform = "translateX(0%)";
  position_x_subtract = 0;
  start_position_x = 0;
}

slider_row.addEventListener("mousedown", function (e) {
  is_mouse_pressed = true;
  click_start_here_x = e.clientX;
  position_x_subtract = e.clientX - start_position_x;
});

slider_row.addEventListener("mousemove", function (e) {
  if (is_mouse_pressed) {
    slider_item[slider_count_moves].classList.remove("transition-variable");
    start_position_x = e.clientX - position_x_subtract;
    slider_item[slider_count_moves].style.transform =
      "translateX(" + start_position_x + "px)";
  }
});

slider_row.addEventListener("mouseup", function (e) {
  slider_item[slider_count_moves].classList.add("transition-variable");
  is_mouse_pressed = false;
  click_stop_here_x = e.clientX;
  sub_click_start_click_stop = click_stop_here_x - click_start_here_x;
  grater_than_third_screen_with = parseInt(
    sub_click_start_click_stop / (0.1 * slider_row.clientWidth)
  );
  position_x_subtract = start_position_x;
  if (grater_than_third_screen_with < 0) {
    if (slider_count_moves < max_slider_items) {
      from_right_to_left();
    } else {
      return_to_normal_position();
    }
  } else if (grater_than_third_screen_with > 0) {
    if (slider_count_moves > 0) {
      form_left_to_right();
    } else {
      return_to_normal_position();
    }
  } else {
    return_to_normal_position();
  }
});

slider_row.addEventListener("mouseleave", function (e) {
  if (is_mouse_pressed) {
    slider_item[slider_count_moves].classList.add("transition-variable");
    is_mouse_pressed = false;
    click_stop_here_x = e.clientX;
    sub_click_start_click_stop = click_stop_here_x - click_start_here_x;
    grater_than_third_screen_with = parseInt(
      sub_click_start_click_stop / (0.1 * slider_row.clientWidth)
    );
    position_x_subtract = start_position_x;
    if (grater_than_third_screen_with < 0) {
      if (slider_count_moves < max_slider_items) {
        from_right_to_left();
      } else {
        return_to_normal_position();
      }
    } else if (grater_than_third_screen_with > 0) {
      if (slider_count_moves > 0) {
        form_left_to_right();
      } else {
        return_to_normal_position();
      }
    } else {
      return_to_normal_position();
    }
  }
});

slider_row.addEventListener("touchstart", e => {
  is_mouse_pressed = true;
  // touch list (a list of the finger that touched the screen)
  [...e.changedTouches].forEach(touch =>{
    click_start_here_x = touch.pageX;
    position_x_subtract = touch.pageX - start_position_x;
    
  });
});


slider_row.addEventListener("touchend", e => {
  slider_item[slider_count_moves].classList.add("transition-variable");
  is_mouse_pressed = false;
  [...e.changedTouches].forEach(touch => {
    click_stop_here_x = touch.pageX;
  });
  sub_click_start_click_stop = click_stop_here_x - click_start_here_x;
  grater_than_third_screen_with = parseInt(
    sub_click_start_click_stop / (0.1 * slider_row.clientWidth)
  );
  position_x_subtract = start_position_x;
  if (grater_than_third_screen_with < 0) {
    if (slider_count_moves < max_slider_items) {
      from_right_to_left();
    } else {
      return_to_normal_position();
    }
  } else if (grater_than_third_screen_with > 0) {
    if (slider_count_moves > 0) {
      form_left_to_right();
    } else {
      return_to_normal_position();
    }
  } else {
    return_to_normal_position();
  }
});



slider_row.addEventListener("touchmove", e => {
  if (is_mouse_pressed) {
    slider_item[slider_count_moves].classList.remove("transition-variable");
    [...e.changedTouches].forEach(touch => {
      
      start_position_x = touch.pageX - position_x_subtract;
    });
    slider_item[slider_count_moves].style.transform =
      "translateX(" + start_position_x + "px)";
  }
});

// slider mouse using btns dots
function slider_btns_on_click(index=0) {
  if(slider_count_moves < index) {
    from_right_to_left(index);
  } else {
    form_left_to_right(index);
  }
}