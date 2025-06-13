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