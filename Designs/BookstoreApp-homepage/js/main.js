var reloaded;
var reloaded2;
var reloaded3;
var reloaded4;
var slider_fade_counter;
var new_releases_slider_fade_counter;
var is_first_side_bar_done;
var is_second_side_bar_done;
var stor_x_position_onclick;
var stor_y_position_onclick;
var stor_x_position_off;
var stor_y_position_off;
var animation_time_out = 400;

document.addEventListener("mousemove", function (e) {
  stor_x_position_onclick = e.clientX;
  stor_y_position_onclick = e.clientY;
  stor_x_position_off = e.offsetX;
  stor_y_position_off = e.offsetY;
});

function window_onload() {
  reloaded = true;
  reloaded2 = true;
  reloaded3 = true;
  reloaded4 = true;
  is_first_side_bar_done = false;
  is_second_side_bar_done = false;
  slider_fade_counter = 0;
  new_releases_slider_fade_counter = 0;
}

// always use this with functions
window.onload = window_onload();

function add_display_none_to_element() {
  for(element in arguments) {
    // arguments here is like *args in python, that can take endless value
    arguments[element].classList.add("display-none");
  }
  
}

function remove_display_none_to_element() {
  for(element in arguments) {
    // arguments here is like *args in python, that can take endless value
    arguments[element].classList.remove("display-none");
  }
  
}

function validate(check, close_from_x = false) {
  // alert("clicked");
  var left_sidebar = document.querySelector(".left-side-bar");
  var left_side_bar_menu = document.querySelector(".left-side-menu");
  var left_side_bar_menu_width = left_side_bar_menu.clientWidth;
  if (check) {
    remove_display_none_to_element(left_sidebar, left_side_bar_menu);
    left_sidebar.classList.remove("left-side-bar-animation-reverse");
    left_side_bar_menu.classList.remove("left-side-menu-animation-reverse");
    left_sidebar.classList.toggle("left-side-bar-active");
    left_side_bar_menu.classList.toggle("left-side-menu-active");
    is_first_side_bar_done = true;
  } else {
    if (
      stor_x_position_onclick > left_side_bar_menu_width ||
      close_from_x === true
    ) {
      left_sidebar.classList.add("left-side-bar-animation-reverse");
      left_side_bar_menu.classList.add("left-side-menu-animation-reverse");
      setTimeout(add_display_none_to_element, animation_time_out, left_sidebar, left_side_bar_menu);
      left_side_bar_menu.classList.remove("left-side-menu-active");
      left_sidebar.classList.remove("left-side-bar-active");
      is_first_side_bar_done = false;
    }
  }
}

function validate2(check, index = 0) {
  // takes the element from DOM 
  // This class name "other-side-bar-page" is repeated fro other nested left side bar, so we use the index to indicate which one 
  inside_side_bar_list = document.getElementsByClassName("other-side-bar-page")[
    index
  ];
  // This condition check if the main side bar is open or not
  if (is_first_side_bar_done) {
    // This condition check if the function is call to open or close the nested side bare 
    if (check) {
      remove_display_none_to_element(inside_side_bar_list);
      inside_side_bar_list.classList.remove(
        "other-side-bar-page-reverse-animation"
      );
      is_second_side_bar_done = true;
    } else {
      inside_side_bar_list.classList.add(
        "other-side-bar-page-reverse-animation"
      );
      setTimeout(add_display_none_to_element, animation_time_out, inside_side_bar_list);
      is_second_side_bar_done = false;
    }
  }
}

function validate3(check, index) {
  var inside_cubic_bar_list = document.getElementsByClassName(
    "other-side-bar-page-cubic"
  )[index];
  if (is_second_side_bar_done) {
    if (check) {
      remove_display_none_to_element(inside_cubic_bar_list);
      inside_cubic_bar_list.classList.remove(
        "other-side-bar-page-reverse-animation"
      );
    } else {
      inside_cubic_bar_list.classList.add(
        "other-side-bar-page-reverse-animation"
      );
      setTimeout(add_display_none_to_element, animation_time_out, inside_cubic_bar_list);
    }
  }
}

function open_coles_cart_menu(check, from_out = false) {
  var cart_menu_parent = document.getElementsByClassName(
    "cart-right-side-bar-menu"
  )[0];
  var cart_menu = document.getElementsByClassName("cart-menu")[0];
  var window_width = window.innerWidth;
  if (check) {
    if (reloaded4) {
      remove_display_none_to_element(cart_menu_parent, cart_menu);
      cart_menu.classList.remove("cart-menu-animation-reverse");
      reloaded4 = false;
    } else {
      cart_menu_parent.classList.remove(
        "cart-right-side-bar-menu-animation-reverse"
      );
      cart_menu.classList.remove("cart-menu-animation-reverse");
      remove_display_none_to_element(cart_menu_parent, cart_menu);

    }
  } else {
    if (
      window_width - stor_x_position_onclick > cart_menu.clientWidth ||
      !from_out
    ) {
      cart_menu.classList.add("cart-menu-animation-reverse");
      cart_menu_parent.classList.add(
        "cart-right-side-bar-menu-animation-reverse"
      );
      setTimeout(add_display_none_to_element, animation_time_out, cart_menu, cart_menu_parent);
    }
  }
}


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

// Featured books fade slider
var slider_fade_element = document.getElementsByClassName("grid-featured-books");
var slider_buttons = document.getElementsByClassName("slider-category");


function fade_slider(index=0) {
  slider_fade_element[slider_fade_counter].classList.remove("animation-fade");
  slider_buttons[slider_fade_counter].classList.remove("active_underline");
  slider_fade_element[slider_fade_counter].classList.add("display-none");
  slider_fade_counter = index;
  slider_fade_element[slider_fade_counter].classList.remove("display-none");
  slider_fade_element[slider_fade_counter].classList.add("animation-fade");
  slider_buttons[slider_fade_counter].classList.add("active_underline");
}

// New Releases slider
var new_releases_slider_fade_element = document.getElementsByClassName("new-releases-body-grid");
var new_releases_slider_buttons = document.getElementsByClassName("new-releases-display-btn");


function new_releases_fade_slider(index=0) {
  if (index <= document.querySelectorAll("#new-releases-section .new-releases-body-grid").length - 1) {
    new_releases_slider_fade_element[new_releases_slider_fade_counter].classList.remove("animation-fade");
    new_releases_slider_buttons[new_releases_slider_fade_counter].classList.remove("new-releases-active-btn");
    new_releases_slider_fade_element[new_releases_slider_fade_counter].classList.add("display-none");
    new_releases_slider_fade_counter = index;
    new_releases_slider_fade_element[new_releases_slider_fade_counter].classList.remove("display-none");
    new_releases_slider_fade_element[new_releases_slider_fade_counter].classList.add("animation-fade");
    new_releases_slider_buttons[new_releases_slider_fade_counter].classList.add("new-releases-active-btn");
  }
  
}

function on_click_go_to_link(link="") {
  console.log("here on_click_go_to_link");
  window.location.href = link;
}

function window_on_load_update_copyright() {
  var current_year = new Date()
  document.getElementsByClassName("copy-right-update-year")[0].insertAdjacentText("afterend", current_year.getFullYear());
}

window.onload = window_on_load_update_copyright();

function header_add_shadow_on_window_scroll() {
  if (document.body.scrollTop > 50 || document.documentElement.scrollTop > 50) {
    document.getElementById("header-nav").classList.add("shadow")
  } else {
    document.getElementById("header-nav").classList.remove("shadow")
  }
}

window.onscroll = function(){header_add_shadow_on_window_scroll()};





