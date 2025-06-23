// The slider code of the home page
let slider = document.querySelector("#slider");
let inner_slider = document.getElementsByClassName("slider-item");
let slider_btns = document.getElementsByClassName("slider-btn");
let startX = 0;
let mouse_position_x;
let pressed = false;
let the_middle_of_screen = window.innerWidth / 2;
let mouse_clicked_here;
let position_slider = 0;
let set_time_out_duration_time = 200;
let slider_max_num = parseInt(
  document.getElementsByClassName("slider-max-num")[0].innerHTML
);

function slider_item_to_right() {
  inner_slider[position_slider].classList.add("animation-right-to-left");
  inner_slider[position_slider].classList.remove("animation-left-to-right");
  inner_slider[position_slider].classList.remove("animation-to-normal");
}

function slider_item_to_left() {
  inner_slider[position_slider].classList.add("animation-left-to-right");
  inner_slider[position_slider].classList.remove("animation-right-to-left");
  inner_slider[position_slider].classList.remove("animation-to-normal");
}

function slider_next_item_to_right() {
  inner_slider[position_slider - 1].classList.add("display-none");
  inner_slider[position_slider - 1].style.transform = "translateX(" + 0 + "%)";
  inner_slider[position_slider].classList.remove("animation-left-to-right");
  inner_slider[position_slider].classList.remove("animation-to-normal");
  inner_slider[position_slider].classList.remove("display-none");
}

function slider_next_item_to_left() {
  inner_slider[position_slider + 1].classList.add("display-non");
  inner_slider[position_slider + 1].style.transform = "translateX(" + 0 + "%)";
  inner_slider[position_slider].classList.remove("animation-right-to-left");
  inner_slider[position_slider].classList.remove("animation-to-normal");
  inner_slider[position_slider].classList.remove("display-none");
}

function slider_item_to_normal() {
  inner_slider[position_slider].classList.add("animation-to-normal");
  inner_slider[position_slider].classList.remove("animation-left-to-right");
  inner_slider[position_slider].classList.remove("animation-right-to-left");
  startX = 0;
  if (position_slider > slider_max_num - 1) {
    position_slider = 0;
  }
}

slider.addEventListener("mousedown", function (e) {
  pressed = true;
  mouse_position_x = e.clientX - startX;
  mouse_clicked_here = e.clientX;
});


slider.addEventListener("mouseup", function (e) {
  pressed = false;
  startX = 0;
  if (
    e.clientX < mouse_clicked_here &&
    e.clientX < the_middle_of_screen + 100 &&
    position_slider < slider_max_num - 1
  ) {
    slider_item_to_right();
    mouse_clicked_here = e.clientX;
    slider_btns[position_slider].classList.remove("active");
    position_slider++;
    slider_btns[position_slider].classList.add("active");
    setTimeout(slider_next_item_to_right, set_time_out_duration_time);
  } else if (
    e.clientX > mouse_clicked_here &&
    e.clientX > the_middle_of_screen - 100 &&
    position_slider > 0
  ) {
    slider_item_to_left();
    mouse_clicked_here = e.clientX;
    slider_btns[position_slider].classList.remove("active");
    position_slider--;
    slider_btns[position_slider].classList.add("active");
    setTimeout(slider_next_item_to_left, set_time_out_duration_time);
  } else {
    slider_item_to_normal();
    mouse_clicked_here = e.clientX;
  }
});

slider.addEventListener("mouseleave", function (e) {
  if (pressed) {
    pressed = false;
    startX = 0;
    if (
      e.clientX < mouse_clicked_here &&
      e.clientX < the_middle_of_screen + 100 &&
      position_slider < slider_max_num - 1
    ) {
      slider_item_to_right();
      mouse_clicked_here = e.clientX;
      slider_btns[position_slider].classList.remove("active");
      position_slider++;
      slider_btns[position_slider].classList.add("active");
      setTimeout(slider_next_item_to_right, set_time_out_duration_time);
    } else if (
      e.clientX > mouse_clicked_here &&
      e.clientX > the_middle_of_screen - 100 &&
      position_slider > 0
    ) {
      slider_item_to_left();
      mouse_clicked_here = e.clientX;
      slider_btns[position_slider].classList.remove("active");
      position_slider--;
      slider_btns[position_slider].classList.add("active");
      setTimeout(slider_next_item_to_left, set_time_out_duration_time);
    } else {
      slider_item_to_normal();
      mouse_clicked_here = e.clientX;
    }
  }
});

// For touchscreen
slider.addEventListener("touchstart", e => {
  pressed = true;
  // touch list (a list of the finger that touched the screen)
  [...e.changedTouches].forEach(touch =>{
    mouse_position_x = touch.page - startX;
    mouse_clicked_here = touch.pageX;
  });
});


slider.addEventListener("touchend", e => {
  pressed = false;
  startX = 0;
  var touchEnded;
  [...e.changedTouches].forEach(touch => {
    touchEnded = touch.pageX;
  });
  if (
    touchEnded < mouse_clicked_here &&
    touchEnded < the_middle_of_screen + 100 &&
    position_slider < slider_max_num - 1
  ) {
    slider_item_to_right();
    mouse_clicked_here = touchEnded;
    slider_btns[position_slider].classList.remove("active");
    position_slider++;
    slider_btns[position_slider].classList.add("active");
    setTimeout(slider_next_item_to_right, set_time_out_duration_time);
  } else if (
    touchEnded > mouse_clicked_here &&
    touchEnded > the_middle_of_screen - 100 &&
    position_slider > 0
  ) {
    slider_item_to_left();
    mouse_clicked_here = touchEnded;
    slider_btns[position_slider].classList.remove("active");
    position_slider--;
    slider_btns[position_slider].classList.add("active");
    setTimeout(slider_next_item_to_left, set_time_out_duration_time);
  } else {
    slider_item_to_normal();
    mouse_clicked_here = touchEnded;
  }
});

slider.addEventListener("touchmove", e => {
  if (pressed) {
    inner_slider[position_slider].classList.remove("animation-left-to-right");
    inner_slider[position_slider].classList.remove("animation-right-to-left");
    inner_slider[position_slider].classList.remove("animation-to-normal");
    [...e.changedTouches].forEach(touch => {
      startX = touch.pageX - mouse_position_x;
    });
    
    inner_slider[position_slider].style.transform =
      "translateX(" + startX + "px)";
  } else {
    return;
  }
});

// -------------------------------

slider.addEventListener("mousemove", function (e) {
  if (pressed) {
    inner_slider[position_slider].classList.remove("animation-left-to-right");
    inner_slider[position_slider].classList.remove("animation-right-to-left");
    inner_slider[position_slider].classList.remove("animation-to-normal");
    e.preventDefault();
    startX = e.clientX - mouse_position_x;
    inner_slider[position_slider].style.transform =
      "translateX(" + startX + "px)";
  } else {
    return;
  }
});

function slider_btns_on_click(index = 0) {
  var slider_btn = document.getElementsByClassName("slider-btn");
  if (position_slider != index) {
    if (index > position_slider) {
      slider_item_to_right();
      console.log("position_slider before index to right" + position_slider);
      slider_btn[position_slider].classList.remove("active");
      position_slider = index;
      console.log("position_slider after index to right" + position_slider);
      slider_btn[index].classList.add("active");
      setTimeout(slider_next_item_to_right, set_time_out_duration_time);
    } else {
      slider_item_to_left();
      console.log("position_slider before index to left" + position_slider);
      slider_btn[position_slider].classList.remove("active");
      position_slider = index;
      console.log("position_slider after index to left" + position_slider);
      slider_btn[index].classList.add("active");
      setTimeout(slider_next_item_to_left, set_time_out_duration_time);
    }
  }
}


