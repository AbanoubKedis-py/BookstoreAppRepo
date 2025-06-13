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
  initialize_on_click_event_for_all_anchor();
}

// For the loader window
window.addEventListener("load", function(){
  var loader = this.document.querySelector(".loader-container");

  loader.classList.add("animation-fade-reverse");
  setTimeout(add_display_none_to_element, animation_time_out, loader);
});

window.addEventListener("submit", function(){
  var loader = this.document.querySelector(".loader-container");

  loader.classList.remove("display-none");
  loader.classList.add("animation-fade");
  loader.classList.remove("animation-fade-reverse");
});

document.getElementsByTagName("title")[0].addEventListener("change", function(){
  console.log("here");
  var loader = this.document.querySelector(".loader-container");

  loader.classList.remove("display-none");
  loader.classList.add("animation-fade");
  loader.classList.remove("animation-fade-reverse");
});

function header_add_shadow_on_window_scroll() {
  if (document.body.scrollTop > 50 || document.documentElement.scrollTop > 50) {
    document.getElementById("header-nav").classList.add("shadow")
  } else {
    document.getElementById("header-nav").classList.remove("shadow")
  }
}

function initialize_on_click_event_for_all_anchor() {
  var get_all_a_tags = document.getElementsByTagName("a");
  for(var i=0; i < get_all_a_tags.length; i++) {
    if(!get_all_a_tags[i].classList.contains("link-not-go-anywhere")){
      get_all_a_tags[i].addEventListener("click", function(){
        var loader = document.querySelector(".loader-container");            
        loader.classList.remove("display-none");
        loader.classList.add("animation-fade");
        loader.classList.remove("animation-fade-reverse");
        window.addEventListener("load", function(){
          setTimeout(add_display_none_to_element, animation_time_out, loader);
        });
      });
    }
  }
}

window.onscroll = function(){header_add_shadow_on_window_scroll()};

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
  console.log("stor_x_position_onclick" + stor_x_position_onclick);
  if (check) {
    remove_display_none_to_element(left_sidebar, left_side_bar_menu);
    left_sidebar.classList.remove("left-side-bar-animation-reverse");
    left_side_bar_menu.classList.remove("left-side-menu-animation-reverse");
    left_sidebar.classList.toggle("left-side-bar-active");
    left_side_bar_menu.classList.toggle("left-side-menu-active");
    is_first_side_bar_done = true;
  } else {
    if (
      stor_x_position_onclick < window.innerWidth - left_side_bar_menu_width ||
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

function window_on_load_update_copyright() {
  var current_year = new Date()
  document.getElementsByClassName("copy-right-update-year")[0].insertAdjacentText("afterend", current_year.getFullYear());
}

window.onload = window_on_load_update_copyright();







 