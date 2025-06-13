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