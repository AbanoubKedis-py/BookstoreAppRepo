var slider_counter;
var max_counter;
var moves5 = 4;
var moves3 = 2;
var moves2 = 1;
let position_x = 0;
let slider_external;
let percentage_of_move = 20; 

function window_reloaded() {
  slider_counter = 0;
  max_counter = document.querySelectorAll("#best-selling-section .slider-item").length - 1;
  slider_external = document.getElementsByClassName("slider-frame")[0];
}
// always use this with functions
window.onload = window_reloaded();
// This code is the slider movement using buttons (arrows or dots)
// The slider gives issue when the window is resized, this function has solved this issue
// The issue was that the slider was not be updated when the window is resized.
window.addEventListener("resize", function () {
  var slider = document.getElementsByClassName("frame-to-move")[0];
  if (window.innerWidth >= 910 && window.innerWidth <= 1359) {
    slider.style.transform = "translateX(0%)";
    document
      .querySelectorAll(".bestselling-slider-btns-3 .bestselling-slider-btn")
    [slider_counter].classList.remove("active");
    slider_counter = 0;
    document
      .querySelectorAll(".bestselling-slider-btns-3 .bestselling-slider-btn")
    [slider_counter].classList.add("active");
    percentage_of_move = 20;
  } else if (window.innerWidth < 910 && window.innerWidth >= 600) {
    slider.style.transform = "translateX(0%)";
    document
      .querySelectorAll(".bestselling-slider-btns-2 .bestselling-slider-btn")
    [slider_counter].classList.remove("active");
    slider_counter = 0;
    document
      .querySelectorAll(".bestselling-slider-btns-2 .bestselling-slider-btn")
    [slider_counter].classList.add("active");
    percentage_of_move = 100/3;
  }
});

function return_to_normal() {
  var slider = document.getElementsByClassName("frame-to-move")[0];
  slider.style.transform = "translateX(-" + slider_counter * percentage_of_move + "%)";
}

function return_to_normal_touch(percentage = 100 / 3) {
  var slider = document.getElementsByClassName("frame-to-move")[0];
  slider.style.transform = "translateX(-" + slider_counter * percentage + "%)";
}
// Modifying
function bestselling_slider_bnts(left = false) {
  var slider = document.getElementsByClassName("frame-to-move")[0];
  slider.classList.add("transition-03s");
  if (left) {
    if (slider_counter < max_counter - moves5) {
      slider_counter++;
      slider.style.transform = "translateX(-" + slider_counter * percentage_of_move + "%)";
      starTpX = ((slider_counter * percentage_of_move) / 100) * slider.clientWidth;
    } else {
      slider.style.transform =
        "translateX(-" + (slider_counter + 1) * percentage_of_move + "%)";
      setTimeout(return_to_normal, 200);
    }
  } else {
    if (slider_counter > 0) {
      slider_counter--;
      slider.style.transform = "translateX(-" + slider_counter * percentage_of_move + "%)";
      starTpX = ((slider_counter * percentage_of_move) / 100) * slider.clientWidth;
    } else {
      slider.style.transform =
        "translateX(+" + (slider_counter + 1) * percentage_of_move + "%)";
      setTimeout(return_to_normal, 200);
    }
  }
}

function slider_btns_with_dots_3(index = 0) {
  var slider = document.getElementsByClassName("frame-to-move")[0];
  slider.classList.add("transition-03s");
  slider.style.transform = "translateX(-" + index * (100 / 3) + "%)";
  document
    .querySelectorAll(".bestselling-slider-btns-3 .bestselling-slider-btn")
  [slider_counter].classList.remove("active-slider-btn-dots");
  slider_counter = index;
  document
    .querySelectorAll(".bestselling-slider-btns-3 .bestselling-slider-btn")
  [slider_counter].classList.add("active-slider-btn-dots");
  start_xp_touch_screen_tablet = parseInt(slider_counter * ((100 / 3 / 100) * slider.clientWidth));
}

function slider_btns_with_dots_2(index = 0) {
  var slider = document.getElementsByClassName("frame-to-move")[0];
  slider.classList.add("transition-03s");
  slider.style.transform = "translateX(-" + index * (100 / 2) + "%)";
  document.querySelectorAll(".bestselling-slider-btns-2 .bestselling-slider-btn")[slider_counter].classList.remove("active-slider-btn-dots");
  slider_counter = index;
  document.querySelectorAll(".bestselling-slider-btns-2 .bestselling-slider-btn")[slider_counter].classList.add("active-slider-btn-dots");
  start_xp_touch_screen_tablet = parseInt(slider_counter * ((0.5) * slider_touch.clientWidth));
}

// --------------------------------------------------------------

// The code is for the slider movement  using the mouse
let isPressed = false; // This variable is used to know if the mouse is clicked of not
let starTpX = 0; // This variable is used to know from which the slider frame should start to move
let click_stop_here = 0; // This variable store the value of the px from which the mouse is up and stop to move -------------|
let click_start_here = 0; // This variable stores the value of the px from which the mouse is down and then starts to move ---|--> Those two variables are used in the event of "mouseup" and "mouseleave" to know how many px the mouse had moved
let slider_mouse = document.getElementById("bestselling-slider"); // This variable store the slider element
let how_many_movement = 0; // This variable tells us how many movements we could have from the movement of the mouse, and here the equation
// (click_stop_here - click_start_here)/((0.2)*slider_mouse.clientWidth)
// (click_stop_here - click_start_here) the size of movement that the mouse made
// (0.2) is the percentage of (20/100) and tells us the width needed to display the slider item (the slider item width could be 20, 30, or 50 percent)
// (slider_mouse.clientWidth) tell us the slider width
// In other words, the equation gives up how much movement could have from the range of movement that the mouse had done
let mouse_is_up = false; // This boolean variable is used to separate the code inside mouseup and mouseleave events

// Here is added an event listener to the slider element, and this event will trigger when the mouse is clicked on this particular element
slider_external.addEventListener("mousedown", function (e) {
  isPressed = true; // Tell that the mouse was clicked on this element (This variable will make the condition of if(isPressed), inside the mousemove event listener, true so that the slider will move)
  position_x = e.clientX + starTpX; // Store the position of x from which the slider should move.
  // The reason for which i made the position_x variable store the value like that is following:
  // 1) The slider (in desktop screen) show five items at one
  // 2) The slider have element with width greater thant the width of it's parent (will make overflow-x)\
  // So when its start to move form right to left, the movement is negative; so i should balance it with positive starTpX
  click_start_here = e.clientX; // Store the position of x in which the mouse is clicked.
  mouse_is_up = false; // Tell's that the mouse is not released yet
});

// Here is added another event listener to the slider element, and this event will trigger when the mouse is moving over this element
slider_external.addEventListener("mousemove", function (e) {
  // This condition will work only, when the mouse is clicked over the slider element
  if (isPressed) {
    slider_mouse.classList.add("pointer-event-none"); // to prevent the <a></a> link action while moving
    slider_mouse.classList.remove("transition-03s"); // Here is removed the class that gives the element a transition, so the movement of the slider will be easy to drag
    starTpX = e.clientX - position_x; // This variable takes the value of the point from which the slider should have moved
    slider_mouse.style.transform = "translateX(" + starTpX + "px)"; // Here the slider is moved by the value form the variable starTpX
  }
});

// Here is added another event listener to the slider element, and this event will trigger when the mouse is released
slider_external.addEventListener("mouseup", function (e) {
  mouse_is_up = true; // Tell that the mouse is released, so the code inside the mouseleave will not work (because it works only if the mouse leaves the area of the slider element without being released)
  slider_mouse.classList.add("transition-03s"); // Re-add the transition effect to the slider so the slide will bounce to its position smoothly
  slider_mouse.classList.remove("pointer-event-none"); // Allow the <a></a> link action while mouse is released
  isPressed = false; // Tell that the mouse is released, so the slider will not move
  click_stop_here = e.clientX; // Here is stored the value of the px in which the mouse is released.
  how_many_movement = parseInt((click_stop_here - click_start_here) / ((percentage_of_move/100) * slider_mouse.clientWidth)); // Retrieve how many movements we could have from the range of movement of the mouse (from its starting point to its ending point), we take only the integer value using parseInt method
  // This condition checks if the movement is negative (from right to left) to be executed
  if (how_many_movement < 0) {
    how_many_movement = Math.abs(how_many_movement); // Here we convert the negative to positive, to use it with the slider_counter variable
    // Here we increment the value inside the slider_counter by the movements that the mouse has given us
    slider_counter += how_many_movement - 1; // -1 to avoid the over movements
    // Here is checked if the slider_counter is smaller than the max items cloud be displayed
    if (slider_counter < max_counter - moves5) {
      bestselling_slider_bnts(true); // using this function to move the slider to left
      starTpX = parseInt(slider_counter * ((percentage_of_move/100) * slider_mouse.clientWidth)); // Stores the new position of the x from which the new slide movement should start
    } else {
      // When the previous condition is not true (the slider value is grated than the max items cloud be displayed)
      // Here the slider_counter is reset to the max value
      slider_counter = max_counter - moves5;
      return_to_normal(); // This function will return the slider to its normal position before being moved
      starTpX = parseInt(slider_counter * ((percentage_of_move/100) * slider_mouse.clientWidth)); // Stores the new position of the x from which the new slide movement should start
    }
    // This condition checks if the movement is positive (from left to right) to be executed
  } else if (how_many_movement > 0) {
    // Here we decrement the value inside the slider_counter by the movements that the mouse has given us
    slider_counter -= how_many_movement - 1; // -1 to avoid the over movements
    // Here is checked if the slider_counter is grater than the min items cloud be displayed
    if (slider_counter > 0) {
      bestselling_slider_bnts(false); // using this function to move the slider to right
      starTpX = parseInt(slider_counter * ((percentage_of_move/100) * slider_mouse.clientWidth)); // Stores the new position of the x from which the new slide movement should start
    } else {
      // When the previous condition is not true (the slider value is smaller than the min items cloud be displayed)
      slider_counter = 0; // Here the slider_counter is reset to the min value
      return_to_normal(); // This function will return the slider to its normal position before being moved
      starTpX = parseInt(slider_counter * ((percentage_of_move/100) * slider_mouse.clientWidth)); // Stores the new position of the x from which the new slide movement should start
    }
    // Here check if the movement is neutral, not negative neither positive (equal 0)
  } else {
    return_to_normal(); // This function will return the slider to its normal position before being moved
    starTpX = parseInt(slider_counter * ((percentage_of_move/100) * slider_mouse.clientWidth)); // Stores the new position of the x from which the new slide movement should start
  }
});

// Here is added another event listener to the slider element, and this event will trigger when the mouse is moved out of the slider element
// Will do the same thing as the event listener mouseup, but only when the mouse is out the slide element with out being release
// using only this condition if(!mouse_is_up)
slider_external.addEventListener("mouseleave", function (e) {
  slider_mouse.classList.add("transition-03s");
  slider_mouse.classList.remove("pointer-event-none"); // Allow the <a></a> link action while mouse is released
  isPressed = false;
  click_stop_here = e.clientX;
  position_x = click_stop_here;
  how_many_movement = parseInt(
    (click_stop_here - click_start_here) / ((percentage_of_move/100) * slider_mouse.clientWidth)
  );
  if (how_many_movement < 0) {
    how_many_movement = Math.abs(how_many_movement);
    if (!mouse_is_up) {
      slider_counter += how_many_movement - 1;
      if (slider_counter < max_counter - moves5) {
        bestselling_slider_bnts(true);
        starTpX = parseInt(slider_counter * ((percentage_of_move/100) * slider_mouse.clientWidth));
      } else {
        slider_counter = max_counter - moves5;
        return_to_normal();
        starTpX = parseInt(slider_counter * ((percentage_of_move/100) * slider_mouse.clientWidth));
      }
    }
  } else if (how_many_movement > 0) {
    if (!mouse_is_up) {
      slider_counter -= how_many_movement - 1;
      if (slider_counter > 0) {
        bestselling_slider_bnts(false);
        starTpX = parseInt(slider_counter * ((percentage_of_move/100) * slider_mouse.clientWidth));
      } else {
        slider_counter = 0;
        return_to_normal();
        starTpX = parseInt(slider_counter * ((percentage_of_move/100) * slider_mouse.clientWidth));
      }
    }
  } else {
    if (!mouse_is_up) {
      return_to_normal();
      starTpX = parseInt(slider_counter * ((percentage_of_move/100) * slider_mouse.clientWidth));
    }
  }
  mouse_is_up = true;
});

// This code is the same as the code of slider moving, but works only on the touch screen.
// On Tablets
let isPressedTouchScreenTablet = false;
let isTouchEndTablet = false;
let click_start_here_touch_screen_tablet = 0;
let click_stop_here_touch_screen_tablet = 0;
let position_x_touch_screen_tablet = 0;
let start_xp_touch_screen_tablet = 0;
let how_many_movements_touch_screen_tablet = 0;
let slider_touch = document.getElementById("bestselling-slider");

window.addEventListener("resize", function () {
  var slider = document.getElementsByClassName("frame-to-move")[0];
  if (window.innerWidth >= 910 && window.innerWidth <= 1359) {
    isPressedTouchScreenTablet = false;
    isTouchEndTablet = false;
    click_start_here_touch_screen_tablet = 0;
    click_stop_here_touch_screen_tablet = 0;
    position_x_touch_screen_tablet = 0;
    start_xp_touch_screen_tablet = 0;
    how_many_movements_touch_screen_tablet = 0;
    slider.style.transform = "translateX(0%)";
    document.querySelectorAll(".bestselling-slider-btns-3 .bestselling-slider-btn")[slider_counter].classList.remove("active");
    slider_counter = 0;
    document.querySelectorAll(".bestselling-slider-btns-3 .bestselling-slider-btn")[slider_counter].classList.add("active");
  } else if (window.innerWidth < 910) {
    isPressedTouchScreenTablet = false;
    isTouchEndTablet = false;
    click_start_here_touch_screen_tablet = 0;
    click_stop_here_touch_screen_tablet = 0;
    position_x_touch_screen_tablet = 0;
    start_xp_touch_screen_tablet = 0;
    how_many_movements_touch_screen_tablet = 0;
    slider.style.transform = "translateX(0%)";
    document.querySelectorAll(".bestselling-slider-btns-2 .bestselling-slider-btn")[slider_counter].classList.remove("active");
    slider_counter = 0;
    document.querySelectorAll(".bestselling-slider-btns-2 .bestselling-slider-btn")[slider_counter].classList.add("active");
  }
});
slider_external.addEventListener("touchstart", (e) => {
  if (window.innerWidth < 1360 && window.innerWidth > 909) {
    isPressedTouchScreenTablet = true;
    isTouchEndTablet = false;
    [...e.changedTouches].forEach((touch) => {
      position_x_touch_screen_tablet =
        touch.pageX + start_xp_touch_screen_tablet;
      click_start_here_touch_screen_tablet = touch.pageX;
    });
  } else if (window.innerWidth < 910 && window.innerWidth > 600) {
    isPressedTouchScreenTablet = true;
    isTouchEndTablet = false;
    [...e.changedTouches].forEach((touch) => {
      position_x_touch_screen_tablet =
        touch.pageX + start_xp_touch_screen_tablet;
      click_start_here_touch_screen_tablet = touch.pageX;
    });
  }
});

slider_external.addEventListener("touchmove", (e) => {
  if (window.innerWidth < 1360 && window.innerWidth > 909) {
    [...e.changedTouches].forEach((touch) => {
      start_xp_touch_screen_tablet = touch.pageX - position_x_touch_screen_tablet;
    });
    if (isPressedTouchScreenTablet) {
      slider_touch.classList.remove("transition-03s");
      slider_touch.style.transform = "translateX(" + start_xp_touch_screen_tablet + "px)";
    }
  } else if (window.innerWidth < 910 && window.innerWidth > 600) {
    [...e.changedTouches].forEach((touch) => {
      start_xp_touch_screen_tablet = touch.pageX - position_x_touch_screen_tablet;
    });
    if (isPressedTouchScreenTablet) {
      slider_touch.classList.add("pointer-event-none"); // to prevent the <a></a> link action while moving
      slider_touch.classList.remove("transition-03s");
      slider_touch.style.transform = "translateX(" + start_xp_touch_screen_tablet + "px)";
    }
  }

});

slider_external.addEventListener("touchend", (e) => {
  if (window.innerWidth < 1360 && window.innerWidth > 909) {
    isTouchEndTablet = true;
    isPressedTouchScreenTablet = false;
    slider_touch.classList.add("transition-03s");
    slider_touch.classList.remove("pointer-event-none"); // Allow the <a></a> link action while the moving is stop 
    [...e.changedTouches].forEach((touch) => {
      click_stop_here_touch_screen_tablet = touch.pageX;
    });
    how_many_movements_touch_screen_tablet = parseInt((click_stop_here_touch_screen_tablet - click_start_here_touch_screen_tablet) / ((100 / 3 / 100) * slider_touch.clientWidth));
    if (how_many_movements_touch_screen_tablet < 0) {
      var index = slider_counter + Math.abs(how_many_movements_touch_screen_tablet);
      if (index <= max_counter - moves3) {
        slider_btns_with_dots_3(index);
        start_xp_touch_screen_tablet = parseInt(slider_counter * ((100 / 3 / 100) * slider_touch.clientWidth));
      } else {
        return_to_normal_touch(100 / 3);
        start_xp_touch_screen_tablet = parseInt(slider_counter * ((100 / 3 / 100) * slider_touch.clientWidth));
      }
    } else if (how_many_movements_touch_screen_tablet > 0) {
      var index = slider_counter - Math.abs(how_many_movements_touch_screen_tablet);
      if (index >= 0) {
        slider_btns_with_dots_3(index);
        start_xp_touch_screen_tablet = parseInt(slider_counter * ((100 / 3 / 100) * slider_touch.clientWidth));
      } else {
        return_to_normal_touch(100 / 3);
        start_xp_touch_screen_tablet = parseInt(slider_counter * ((100 / 3 / 100) * slider_touch.clientWidth));
      }
    } else {
      return_to_normal_touch(100 / 3);
      start_xp_touch_screen_tablet = parseInt(slider_counter * ((100 / 3 / 100) * slider_touch.clientWidth));
    }
  } else if (window.innerWidth < 910 && window.innerWidth > 600) {
    isTouchEndTablet = true;
    isPressedTouchScreenTablet = false;
    slider_touch.classList.add("transition-03s");
    [...e.changedTouches].forEach((touch) => {
      click_stop_here_touch_screen_tablet = touch.pageX;
    });
    how_many_movements_touch_screen_tablet = parseInt((click_stop_here_touch_screen_tablet - click_start_here_touch_screen_tablet) / ((0.5) * slider_touch.clientWidth));

    if (how_many_movements_touch_screen_tablet < 0) {
      var index = slider_counter + Math.abs(how_many_movements_touch_screen_tablet);
      if (index <= max_counter - moves2) {
        slider_btns_with_dots_2(index);
        start_xp_touch_screen_tablet = parseInt(slider_counter * ((0.5) * slider_touch.clientWidth));
      } else {
        return_to_normal_touch(50);
        start_xp_touch_screen_tablet = parseInt(slider_counter * ((0.5) * slider_touch.clientWidth));
      }
    } else if (how_many_movements_touch_screen_tablet > 0) {
      var index = slider_counter - Math.abs(how_many_movements_touch_screen_tablet);
      if (index >= 0) {
        slider_btns_with_dots_2(index);
        start_xp_touch_screen_tablet = parseInt(slider_counter * ((0.5) * slider_touch.clientWidth));
      } else {
        return_to_normal_touch(50);
        start_xp_touch_screen_tablet = parseInt(slider_counter * ((0.5) * slider_touch.clientWidth));
      }
    } else {
      return_to_normal_touch(50);
      start_xp_touch_screen_tablet = parseInt(slider_counter * ((0.5) * slider_touch.clientWidth));
    }
  }

});

