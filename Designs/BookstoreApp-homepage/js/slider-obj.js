"use strict";
var slider

class Slider {
    // slider universal attributes
    slider_id = "";
    page_language_direction = "lrt";
    slider_external_frame = null;
    slider_internal_frame = null;
    slider_item = null;
    max_items = 0;
    max_item_to_display = 0;
    max_dots_btn = 0;
    slider_counter = 0;
    window_resized = false;
    slider_dots_btn_container = null;
    slider_dot_btn_active_class;
    slider_dot_btn_normal_class;
    slider_dots_added = false;
    slider_dots_old = 0;
    slider_LR_btns = null;
    slider_indexes = null;
    slider_has_dots_btn = false;
    slider_has_right_left_btns = false;
    slider_has_indexes = false;
    mouse_pressed = false;
    touched = false;
    add_timer_to_move = false;
    current_window_width = null;
    slider_how_many_item_to_move = 0;
    slider_click_start_here = 0;
    slider_click_stop_here = 0;
    slider_position_x_start_move = 0;
    slider_position_x_stop_to_move = 0;
    make_responsive = true;
    responsive_map = {};
    slider_range_movement = 0;
    slider_item_size = 0;
    slider_item_per_row = 0;
    current_window_width = null;
    stop = false;

    constructor(slider_selector, options = {}) {
        this.slider_id = document.querySelector(slider_selector);
        if (!this.slider_id) {
            console.error(`Slider container not found for selector: ${selector}`);
            return;
        }
        this.page_language_direction = options.page_language_direction;
        this.slider_external_frame = options.slider_external_frame;
        this.slider_internal_frame = options.slider_internal_frame;
        this.slider_item = options.slider_item;
        this.max_items = options.slider_item.length - 1;
        if (options.slider_has_dots_btn) {
            this.slider_has_dots_btn = options.slider_has_dots_btn;
            this.slider_dots_btn_container = options.slider_dots_btn_container;
            this.slider_dot_btn_active_class = options.slider_dot_btn_active_class;
            this.slider_dot_btn_normal_class = options.slider_dot_btn_normal_class;
        }
        if (options.slider_has_right_left_btns) {
            this.slider_LR_btns = options.slider_LR_btns;
            this.slider_has_right_left_btns = options.slider_has_right_left_btns;

        }

        this.add_timer_to_move = options.add_timer_to_move;
        this.make_responsive = options.make_responsive;
        this.responsive_map = options.responsive_map;


        this.init();

    }

    init() {
        if (this.max_items === 0) {
            console.warn("No item found");
            return;
        }



        this.current_window_width = Object.getOwnPropertyNames(this.responsive_map)[Object.getOwnPropertyNames(this.responsive_map).length - 1];

        this.add_mouse_events();
        if (this.make_responsive) {
            this.add_resize_event();
            this.do_responsive_process();
        } else {
            console.error("The responsive is enabled without the resize map initialization");
        }
    }

    add_resize_event() {
        let that = this;
        window.addEventListener("resize", function () {
            that.do_responsive_process();
            that.adjust_slider_movement();
            that.return_to_normal(that.slider_item_size * 100);
        })
    }


    add_reload_even() {

    }


    add_mouse_events() {
        // for mouse
        this.mouse_down()
        this.mouse_move()
        this.mouse_up();
        this.mouse_leave();
        // for touches
        this.touch_start();
        this.touch_move();
        this.touch_end();
        // add slider left right btn
        if (this.slider_has_right_left_btns) {
            this.slider_goes_left();
            this.slider_goes_right();
        }
    }

    mouse_down() {
        let that = this;
        this.slider_external_frame.addEventListener("mousedown", function (e) {
            if (!that.stop) {
                that.mouse_pressed = true;
                that.event_start(e.clientX);
            }
        });

    }

    mouse_move() {
        let that = this;
        this.slider_external_frame.addEventListener("mousemove", function (e) {
            if (that.mouse_pressed && !that.stop) {
                that.event_start_and_move(e.clientX);
            }
        });
    }

    mouse_up() {
        let that = this;
        this.slider_external_frame.addEventListener("mouseup", function (e) {
            if (!that.stop) that.event_finished(e.clientX);
        });
    }

    mouse_leave() {
        let that = this;
        this.slider_external_frame.addEventListener("mouseleave", function (e) {
            if (that.mouse_pressed && !that.stop) {
                that.event_finished(e.clientX);
            }
        });
    }

    touch_start() {
        let that = this;
        this.slider_external_frame.addEventListener("touchstart", function (e) {
            if (!that.stop) {
                that.touched = true;
                [...e.changedTouches].forEach((touch) => {
                    that.event_start(touch.pageX);
                });
            }
        });
    }

    touch_move() {
        let that = this;
        this.slider_external_frame.addEventListener("touchmove", function (e) {
            if (!that.stop && that.touched) {
                [...e.changedTouches].forEach((touch) => {
                    that.event_start_and_move(touch.pageX);
                });
            }
        });
    }

    touch_end() {
        let that = this;
        this.slider_external_frame.addEventListener("touchend", function (e) {
            if (that.touched && !that.stop) {
                [...e.changedTouches].forEach((touch) => {
                    that.event_finished(touch.pageX);
                });
            }
        });
    }


    event_start(e) {
        let that = this;
        that.slider_click_start_here = e;
        // to make it support the rtl pages
        if (that.page_language_direction == "ltr") {
            that.slider_position_x_stop_to_move = e + that.slider_position_x_start_move;
        } else {
            that.slider_position_x_stop_to_move = e - that.slider_position_x_start_move;
        }


    }

    event_start_and_move(e) {
        let that = this;
        that.slider_internal_frame.classList.add("pointer-event-none");
        that.slider_internal_frame.classList.remove("transition-03s");
        that.slider_position_x_start_move = e - that.slider_position_x_stop_to_move;
        that.slider_internal_frame.style.transform = "translateX(" + that.slider_position_x_start_move + "px)";
    }

    event_finished(e) {
        let that = this;
        that.mouse_pressed = false;
        that.slider_internal_frame.classList.add("transition-03s");
        that.slider_internal_frame.classList.remove("pointer-event-none");
        that.slider_click_stop_here = e;
        that.slider_how_many_item_to_move = parseInt((that.slider_click_stop_here - that.slider_click_start_here) / (that.slider_range_movement * that.slider_internal_frame.clientWidth));
        // to make it support the rtl pages
        if (this.page_language_direction == "ltr") {
            if (that.slider_how_many_item_to_move > 0) {
                if (that.slider_counter - that.slider_how_many_item_to_move >= 0) {
                    that.slider_counter -= that.slider_how_many_item_to_move;
                }

            } else if (that.slider_how_many_item_to_move < 0) {
                if (that.slider_counter + Math.abs(that.slider_how_many_item_to_move) < that.max_item_to_display) {
                    that.slider_counter += Math.abs(that.slider_how_many_item_to_move);
                }
            }
        } else {
            if (that.slider_how_many_item_to_move > 0) {
                if (that.slider_counter + that.slider_how_many_item_to_move < that.max_item_to_display) {
                    that.slider_counter += that.slider_how_many_item_to_move;
                }

            } else if (that.slider_how_many_item_to_move < 0) {
                if (that.slider_counter - Math.abs(that.slider_how_many_item_to_move) >= 0) {
                    that.slider_counter -= Math.abs(that.slider_how_many_item_to_move);
                }
            }
        }
        that.return_to_normal(that.slider_item_size * 100);
        that.adjust_slider_movement();
        that.change_current_index(this.slider_counter);
    }

    adjust_slider_movement() {
        this.slider_position_x_start_move = parseInt(this.slider_counter * (this.slider_item_size * this.slider_internal_frame.clientWidth));
    }


    return_to_normal(percent = 50) {
        // to make it support the rtl pages
        if (this.page_language_direction == "ltr") {
            this.slider_internal_frame.style.transform = "translateX(-" + this.slider_counter * percent + "%)";
        } else {
            this.slider_internal_frame.style.transform = "translateX(+" + this.slider_counter * percent + "%)";
        }
    }

    slider_goes_left() {
        let that = this;
        this.slider_LR_btns[0].addEventListener("click", function (e) {
            if (that.slider_counter - 1 >= 0) {
                that.slider_counter--;
                that.slider_internal_frame.classList.add("transition-03s");
                that.return_to_normal(that.slider_item_size * 100);
                that.slider_position_x_start_move = parseInt(that.slider_counter * (that.slider_item_size * that.slider_internal_frame.clientWidth));
            }
        });
    }

    slider_goes_right() {
        let that = this;
        this.slider_LR_btns[1].addEventListener("click", function (e) {
            if (that.slider_counter + 1 < that.max_item_to_display) {
                that.slider_counter++;
                that.slider_internal_frame.classList.add("transition-03s");
                that.return_to_normal(that.slider_item_size * 100);
                that.slider_position_x_start_move = parseInt(that.slider_counter * (that.slider_item_size * that.slider_internal_frame.clientWidth));
            }
        });
    }

    adjust_window_size_with_slider_counter1() {
        if (this.window_resized && this.slider_counter - (this.max_items - this.max_item_to_display) > 0) {
            this.window_resized = false;
            this.slider_counter -= (this.max_items - this.max_item_to_display);
        }
    }
    adjust_window_size_with_slider_counter2() {
        if (!this.window_resized && this.slider_counter + 1 < this.max_item_to_display) {
            this.slider_counter += (this.max_items - this.max_item_to_display) + 1;
            this.window_resized = true;
        }
    }

    do_responsive_process() {
        if (this.responsive_map) {
            let object = Object.getOwnPropertyNames(this.responsive_map);
            this.slider_dots_added = false;
            if (object.length > 1) {
                for (let i = 0; i < object.length; i++) {
                    if (window.innerWidth >= Number(object[i]) && window.innerWidth < Number(object[i]) + 50 ) {
                        this.current_window_width = object[i];
                        this.window_resized = true;

                    }

                }
                if (window.innerWidth >= Number(this.current_window_width)) {
                    this.item_per_row_gt_or_st_2(Number(this.current_window_width), "gt");
                    this.apply_dots_btn_on_specific_window_size(this.current_window_width, "gt");
                    this.adjust_window_size_with_slider_counter1();
                } else {
                    if (this.responsive_map[this.current_window_width]["st"] != "stop") {
                        this.item_per_row_gt_or_st_2(Number(this.current_window_width), "st");
                        this.apply_dots_btn_on_specific_window_size(this.current_window_width, "st");
                        this.adjust_window_size_with_slider_counter2();
                    } else {
                        this.stop = true;
                    }

                }

            } else {
                let responsive_val = Number(object[0]);
                if (window.innerWidth >= responsive_val) {
                    this.item_per_row_gt_or_st_2(responsive_val, "gt");
                    this.apply_dots_btn_on_specific_window_size(responsive_val + "", "gt");
                    this.adjust_window_size_with_slider_counter1();
                } else {
                    if (this.responsive_map[responsive_val + ""]["st"] != "stop") {
                        this.item_per_row_gt_or_st_2(responsive_val, "st");
                        this.apply_dots_btn_on_specific_window_size(responsive_val + "", "st");
                        this.adjust_window_size_with_slider_counter2();
                    } else {
                        this.stop = true;
                    }
                }
            }
        } else {
            console.error("The responsive map is empty fill it");
        }

    }

    item_per_row_gt_or_st_2(responsive_val, gt_st) {

        if (this.responsive_map[responsive_val + ""][gt_st][0] > 0 && this.responsive_map[responsive_val + ""][gt_st][0] <= 2) {
            this.slider_item_per_row = this.responsive_map[responsive_val + ""][gt_st][0];
            this.slider_range_movement = this.responsive_map[responsive_val + ""][gt_st][1];
            this.slider_item_size = this.responsive_map[responsive_val + ""][gt_st][2];
            this.max_item_to_display = this.max_items;
            if (gt_st == "st" && this.responsive_map[responsive_val + ""][gt_st][2] == 1) {
                this.max_item_to_display = this.max_items + 2;
            }

        } else {
            this.slider_item_per_row = this.responsive_map[responsive_val + ""][gt_st][0];
            this.slider_range_movement = this.responsive_map[responsive_val + ""][gt_st][1];
            this.slider_item_size = this.responsive_map[responsive_val + ""][gt_st][2];
            if ((this.max_items + 1) - this.slider_item_per_row > 1) {
                this.max_item_to_display = (this.max_items + 1) - this.slider_item_per_row + 1;
            } else {
                console.warn("To many item to display for only " + this.max_items);
            }

        }

    }

    apply_dots_btn_on_specific_window_size(responsive_map_attribute_list, gt_st) {
        // create the dots only if the slider dots btn exists
        if (this.slider_has_dots_btn && this.slider_dots_btn_container) {
            // check the condition to add the dots button is added to gt or st list in the window size key
            if (this.responsive_map[responsive_map_attribute_list][gt_st].length > 4) {

                if (this.responsive_map[responsive_map_attribute_list][gt_st][3]) {
                    // to calculate the dots button needed, take the max number of item, subtract it by the items per row and added to the number of item that will be moved
                    // dots_btns_needed = (this.max_items - this.responsive_map[responsive_map_attribute_list][gt_st][gt_st][1]) + responsive_map_attribute_list[gt_st][4]
                    let max_dots_btn_to_generate = (this.max_items - this.responsive_map[responsive_map_attribute_list][gt_st][0]) + this.responsive_map[responsive_map_attribute_list][gt_st][4];
                    console.log("this.slider_counter = " + this.slider_counter + " | max_dots_btn_to_generate = " + max_dots_btn_to_generate);
                    if (!this.slider_dots_added && (this.slider_dots_btn_container.children.length < max_dots_btn_to_generate || this.slider_dots_btn_container.children.length > max_dots_btn_to_generate)) {
                        this.delete_dots_btn(this.slider_dots_btn_container)
                        if (this.slider_counter >= max_dots_btn_to_generate) {
                            this.slider_counter = max_dots_btn_to_generate - 1;
                        } else if (this.slider_counter < 0) {
                            this.slider_counter = 0;
                        }
                        for (let x = 0; x < max_dots_btn_to_generate; x++) {
                            const new_dot = document.createElement("span");
                            new_dot.classList.add(this.slider_dot_btn_normal_class);
                            new_dot.appendChild(document.createTextNode(x + ""))
                            let that = this;
                            if (x == this.slider_counter) {
                                new_dot.classList.add(this.slider_dot_btn_active_class);
                                this.slider_dots_old = x;
                            }
                            new_dot.addEventListener("click", function () {
                                that.move_slider_btn_clicked(Number(this.textContent));
                            });
                            this.slider_dots_btn_container.appendChild(new_dot);
                        }
                        this.slider_dots_added = true;
                    }

                }
            }
        }

    }

    delete_dots_btn(parent) {
        try {
            while (parent.firstChild) {
                // console.log("dot btn deleted: " + parent.firstChild.classList);
                parent.removeChild(parent.firstChild);
            }
            return true;
        } catch (e) {
            return true;
        }

    }

    move_slider_btn_clicked(index) {
        let btns = this.slider_dots_btn_container.children;
        this.slider_internal_frame.classList.add("transition-03s");
        btns[this.slider_dots_old].classList.remove(this.slider_dot_btn_active_class);
        btns[index].classList.add(this.slider_dot_btn_active_class);
        this.slider_counter = index;
        this.slider_dots_old = index;
        this.adjust_slider_movement();
        if (window.innerWidth >= this.current_window_width) {

            this.return_to_normal(this.responsive_map[this.current_window_width]["gt"][2] * 100);
        } else {

            this.return_to_normal(this.responsive_map[this.current_window_width]["st"][2] * 100);
        }
    }

    change_current_index(index) {
        let btns = this.slider_dots_btn_container.children;
        btns[this.slider_dots_old].classList.remove(this.slider_dot_btn_active_class);
        btns[index].classList.add(this.slider_dot_btn_active_class);
        this.slider_dots_old = index;
    }


}


document.addEventListener("DOMContentLoaded", () => {
    const slider1 = new Slider("#best-of-the-week", {
        page_language_direction: document.getElementsByTagName("html")[0].getAttribute("dir"),
        slider_external_frame: document.querySelector("#best-of-the-week .best-of-the-weak-slider-external-frame"),
        slider_internal_frame: document.querySelector("#best-of-the-week .best-of-the-weak-slider-internal-frame"),
        slider_item: document.getElementsByClassName("best-of-the-weak-slider-item"),
        slider_has_dots_btn: true,
        slider_dots_btn_container: document.querySelector("#best-of-the-week "),
        slider_dot_btn_active_class: "active-slider-btn-dots",
        slider_dot_btn_normal_class: "slider-btn-dots",
        slider_has_right_left_btns: true,
        slider_LR_btns: document.querySelectorAll("#best-of-the-week .slider-btn"),
        make_responsive: true,
        responsive_map: {
            1360: {
                // gt = grater than
                // the first item in the list indicate the item that will be displayed per row, the second the range of movement needed to make the slider move, the last is the size of each item that will be moved
                // if you want to add dots btns for you slider in specific width but "true" it here at the end of the list of gt or st and also the range of item that will be moved when the button is clicked
                gt: [2, 0.2, 0.5, true, 1],
                // st = smaller than
                st: [1, 0.2, 1, true, 1],
            },
        },
    });

    function add_shadows(obj) {
        obj.slider_item[obj.slider_counter].classList.remove("shadow-right");
        obj.slider_item[obj.slider_counter].classList.add("shadow-left");

        obj.slider_item[obj.slider_counter + 1].classList.remove("shadow-left");
        obj.slider_item[obj.slider_counter + 1].classList.add("shadow-right");
    }

    slider1.slider_external_frame.addEventListener("mouseup", function (e) {
        add_shadows(slider1);
    });
    slider1.slider_LR_btns[0].addEventListener("click", function (e) {
        add_shadows(slider1);
    });
    slider1.slider_LR_btns[1].addEventListener("click", function (e) {
        add_shadows(slider1);
    });

    const slider2 = new Slider("#best-selling-section", {
        page_language_direction: document.getElementsByTagName("html")[0].getAttribute("dir"),
        slider_external_frame: document.querySelector("#best-selling-section .slider-frame"),
        slider_internal_frame: document.querySelector("#best-selling-section .frame-to-move"),
        slider_item: document.querySelectorAll("#best-selling-section .slider-item"),
        slider_has_dots_btn: true,
        slider_dots_btn_container: document.querySelector("#best-selling-section .slider-btns-dots"),
        slider_dot_btn_active_class: "active-slider-btn-dots",
        slider_dot_btn_normal_class: "slider-btn-dots",
        slider_has_right_left_btns: true,
        slider_LR_btns: document.querySelectorAll("#best-selling-section .slider-btn"),
        make_responsive: true,
        responsive_map: {
            1360: {
                gt: [5, 0.1, (100 / 5) / 100],
                st: [3, 0.2, (100 / 3) / 100, true, 2],
            },

            909: {
                gt: [3, (100 / 3) / 100, (100 / 3) / 100, true, 2],
                st: [2, (100 / 2) / 100, 0.5, true, 2],
            },

            610: {
                gt: [2, (100 / 2) / 100, 0.5, true, 2],
                st: "stop",
            }


        }
    });

    window.addEventListener("resize", function () {
        if (this.innerWidth < 610) {
            slider2.stop = true;
            slider2.slider_counter = 0;
            slider2.adjust_slider_movement();
            slider2.return_to_normal(100);
        } else {
            slider2.stop = false;
        }
    });

    if (window.innerWidth < 610) {
        slider2.stop = true;
        slider2.slider_counter = 0;
        slider2.adjust_slider_movement();
        slider2.return_to_normal(100);

    } else {
        slider2.stop = false;
    }

    const slider3 = new Slider("#favorite-authors", {
        page_language_direction: document.getElementsByTagName("html")[0].getAttribute("dir"),
        slider_external_frame: document.querySelector("#favorite-authors .favorite-authors-slider-external-frame"),
        slider_internal_frame: document.querySelector("#favorite-authors .favorite-authors-slider-internal-frame"),
        slider_item: document.querySelectorAll("#favorite-authors .favorite-authors-slider-item"),
        slider_has_dots_btn: false,
        slider_has_right_left_btns: true,
        slider_LR_btns: document.querySelectorAll("#favorite-authors .slider-btn"),
        make_responsive: true,
        responsive_map: {
            1360: {
                gt: [5, (100 / 5) / 100, (100 / 5) / 100],
                st: [4, (100 / 4) / 100, (100 / 4) / 100],
            },

            910: {
                gt: [4, (100 / 4) / 100, (100 / 4) / 100],
                st: [2, (100 / 2) / 100, (100 / 2) / 100],
            },

            610: {
                gt: [2, (100 / 2) / 100, (100 / 2) / 100],
                st: [1, (100 / 2) / 100, (100 / 1) / 100],
            },
        }
    });

    const slider4 = new Slider("#biographies-books-section", {
        page_language_direction: document.getElementsByTagName("html")[0].getAttribute("dir"),
        slider_external_frame: document.querySelector("#biographies-books-section .biographies-books-slider"),
        slider_internal_frame: document.querySelector("#biographies-books-section .biographies-books-slider-internal-frame"),
        slider_item: document.querySelectorAll("#biographies-books-section .biographies-books-slider-item"),
        slider_has_dots_btn: true,
        slider_dots_btn_container: document.querySelector("#biographies-books-section .biographies-books-slider-btns"),
        slider_dot_btn_active_class: "active-slider-btn-dots",
        make_responsive: true,
        responsive_map:{
            1360: {
                gt: [3, (100 / 3) / 100, (100 / 3) / 100, true, 2],
                st: [2, (100 / 2) / 100, (100 / 2) / 100, true, 2],
            },

            910: {
                gt: [2, (100 / 2) / 100, (100 / 2) / 100, true, 2],
                st: [1, (100 / 1) / 100, (100 / 1) / 100, true, 2],
            },
        },
    });
});