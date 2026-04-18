"use strict";

/**
 * Global variable for external access if needed.
 */
var slider;

/**
 * Slider Class
 * A comprehensive, responsive carousel engine supporting touch/mouse dragging,
 * navigation dots, and multi-breakpoint configurations.
 */
class Slider {
    // --- UNIVERSAL ATTRIBUTES (Maintained for backward compatibility) ---
    slider_id = "";                         // The root container element
    page_language_direction = "ltr";        // Support for "ltr" or "rtl" layouts
    slider_external_frame = null;           // The clipping container (overflow: hidden)
    slider_internal_frame = null;           // The moving container (contains items)
    slider_item = null;                     // List of slider items
    max_items = 0;                          // Total count of items
    slider_counter = 0;                     // Current active index
    slider_dot_btn_active_class = "";       // CSS class for active dot state
    slider_dot_btn_normal_class = "";       // CSS class for normal dot state
    slider_dots_btn_container = null;       // Container element for dots
    slider_LR_btns = null;                  // Array/List of [Prev, Next] buttons
    slider_has_dots_btn = false;            // Flag for dots visibility
    slider_has_right_left_btns = false;     // Flag for button visibility
    make_responsive = true;                 // Enable/Disable responsive processing
    responsive_map = {};                    // Map of window widths to configurations
    stop = false;                           // Disables slider interaction if true

    // --- INTERNAL ENGINE STATE ---
    is_pressed = false;                     // Tracking if mouse/touch is active
    start_x = 0;                            // Initial horizontal position on click/touch
    current_translate = 0;                  // Current pixel translation value
    prev_translate = 0;                     // Translation value from the previous frame
    animation_id = 0;                       // RequestAnimationFrame ID for smooth dragging
    items_per_view = 1;                     // How many items are visible simultaneously
    item_width_percent = 100;               // Calculated width of a single item in %

    /**
     * Constructor
     * Initializes the slider and maps user options to class properties.
     */
    constructor(slider_selector, options = {}) {
        this.slider_id = document.querySelector(slider_selector);
        if (!this.slider_id) {
            console.error(`Slider container not found for selector: ${slider_selector}`);
            return;
        }

        // Map configuration options
        this.page_language_direction = options.page_language_direction || "ltr";
        this.slider_external_frame = options.slider_external_frame;
        this.slider_internal_frame = options.slider_internal_frame;
        this.slider_item = options.slider_item;
        this.max_items = this.slider_item.length;

        // Navigation Dot configuration
        if (options.slider_has_dots_btn) {
            this.slider_has_dots_btn = options.slider_has_dots_btn;
            this.slider_dots_btn_container = options.slider_dots_btn_container;
            this.slider_dot_btn_active_class = options.slider_dot_btn_active_class;
            this.slider_dot_btn_normal_class = options.slider_dot_btn_normal_class || "";
        }

        // Left/Right Button configuration
        if (options.slider_has_right_left_btns) {
            this.slider_LR_btns = options.slider_LR_btns;
            this.slider_has_right_left_btns = options.slider_has_right_left_btns;
        }

        this.make_responsive = options.make_responsive;
        this.responsive_map = options.responsive_map;

        this.init();
    }

    /**
     * Initialization Sequence
     */
    init() {
        if (this.max_items === 0) return;

        this.do_responsive_process();       // Setup initial responsive sizing
        this.add_mouse_events();            // Attach listeners
        
        if (this.make_responsive) {
            this.add_resize_event();        // Handle window resizing
        }

        this.render_dots();                 // Build navigation dots
        this.update_slider_position(false); // Move to starting position without animation
    }

    /**
     * Resize Handler
     * Re-calculates boundaries and layout whenever the window changes size.
     */
    add_resize_event() {
        window.addEventListener("resize", () => {
            this.do_responsive_process();
            this.render_dots();
            this.update_slider_position(false);
        });
    }

    /**
     * Responsive Logic
     * Sorts breakpoints and selects the appropriate configuration based on window.innerWidth.
     */
    do_responsive_process() {
        if (!this.responsive_map) return;

        const width = window.innerWidth;
        // Sort keys numerically to ensure we find the closest valid breakpoint
        const breakpoints = Object.keys(this.responsive_map)
            .map(Number)
            .sort((a, b) => a - b);

        let active_breakpoint = breakpoints[0];
        for (let bp of breakpoints) {
            if (width >= bp) {
                active_breakpoint = bp;
            }
        }

        const settings = this.responsive_map[active_breakpoint];
        // Decide whether to use 'gt' (greater than) or 'st' (smaller than) settings
        let current_config = (width >= active_breakpoint) ? settings.gt : settings.st;

        // If config is "stop", disable interactions and reset
        if (current_config === "stop") {
            this.stop = true;
            this.slider_counter = 0;
            return;
        }

        this.stop = false;
        // config index mapping: [0: items_per_view, 1: items_to_scroll, 2: item_width_decimal]
        this.items_per_view = current_config[0] || 1;
        
        // Calculate item width based on decimal value (e.g., 0.2 = 20%)
        this.item_width_percent = (current_config[2] !== undefined) ? (current_config[2] * 100) : (100 / this.items_per_view);

        // Clamp slider_counter to prevent viewing empty slides at the end
        const max_index = Math.max(0, this.max_items - this.items_per_view);
        if (this.slider_counter > max_index) {
            this.slider_counter = max_index;
        }
    }

    /**
     * Event Binding
     * Connects Mouse and Touch events to the drag engine.
     */
    add_mouse_events() {
        const start = (e) => this.event_start(e);
        const move = (e) => this.event_move(e);
        const end = () => this.event_finished();

        // Desktop Events
        this.slider_external_frame.addEventListener("mousedown", start);
        this.slider_external_frame.addEventListener("mousemove", move);
        window.addEventListener("mouseup", end); // Bound to window for reliable release

        // Mobile Events
        this.slider_external_frame.addEventListener("touchstart", start);
        this.slider_external_frame.addEventListener("touchmove", move, { passive: true });
        this.slider_external_frame.addEventListener("touchend", end);

        // UI Buttons
        if (this.slider_has_right_left_btns && this.slider_LR_btns) {
            this.slider_LR_btns[0].addEventListener("click", () => this.prev());
            this.slider_LR_btns[1].addEventListener("click", () => this.next());
        }
    }

    /**
     * Normalizes horizontal coordinates for both Mouse and Touch.
     */
    get_position_x(e) {
        return e.type.includes("mouse") ? e.pageX : e.touches[0].clientX;
    }

    /**
     * Start Dragging
     */
    event_start(e) {
        if (this.stop) return;
        this.is_pressed = true;
        this.start_x = this.get_position_x(e);
        
        // Remove transitions during manual drag for instantaneous feedback
        this.slider_internal_frame.classList.remove("transition-03s");

        // remove the effect on a tags during motion
        this.slider_internal_frame.classList.add("pointer-event-none");
        // Start high-performance animation loop
        this.animation_id = requestAnimationFrame(() => this.drag_animation());
    }

    /**
     * Move (Dragging)
     */
    event_move(e) {
        if (!this.is_pressed) return;
        const current_x = this.get_position_x(e);
        const diff = current_x - this.start_x;
        this.current_translate = this.prev_translate + diff;
    }

    /**
     * Stop Dragging
     * Snaps to the nearest item based on a 50px threshold.
     */
    event_finished() {
        if (!this.is_pressed) return;
        this.is_pressed = false;
        cancelAnimationFrame(this.animation_id);

        const moved_by = this.current_translate - this.prev_translate;
        const threshold = 50; 
        // return back the effect on a tags during motion
        this.slider_internal_frame.classList.remove("pointer-event-none");
        if (moved_by < -threshold) this.next();
        else if (moved_by > threshold) this.prev();
        else this.update_slider_position(); // Snap back to original position
    }

    /**
     * Drag Loop
     * Updates the CSS transform property 60 times per second.
     */
    drag_animation() {
        if (this.is_pressed) {
            this.slider_internal_frame.style.transform = `translateX(${this.current_translate}px)`;
            requestAnimationFrame(() => this.drag_animation());
        }
    }

    /**
     * Slide to Next
     */
    next() {
        const max_index = Math.max(0, this.max_items - this.items_per_view);
        if (this.slider_counter < max_index) {
            this.slider_counter++;
        }
        this.update_slider_position();
    }

    /**
     * Slide to Previous
     */
    prev() {
        if (this.slider_counter > 0) {
            this.slider_counter--;
        }
        this.update_slider_position();
    }

    /**
     * Snap Position Update
     * Re-calculates final transform based on current index and width.
     */
    update_slider_position(animate = true) {
        if (animate) this.slider_internal_frame.classList.add("transition-03s");
        else this.slider_internal_frame.classList.remove("transition-03s");

        const container_width = this.slider_external_frame.clientWidth;
        const move_width = (container_width * (this.item_width_percent / 100));
        
        this.current_translate = this.slider_counter * -move_width;
        
        // Handle RTL layouts by inverting the translation
        if (this.page_language_direction === "rtl") {
            this.current_translate = -this.current_translate;
        }
        
        this.prev_translate = this.current_translate;
        this.slider_internal_frame.style.transform = `translateX(${this.current_translate}px)`;
        this.update_active_dot();
    }

    /**
     * Dots Generation
     * Creates clickable span elements for each scrollable index.
     */
    render_dots() {
        if (!this.slider_has_dots_btn || !this.slider_dots_btn_container) return;
        
        this.slider_dots_btn_container.innerHTML = "";
        const max_scrollable = Math.max(0, this.max_items - this.items_per_view);
        
        for (let i = 0; i <= max_scrollable; i++) {
            const dot = document.createElement("span");
            dot.className = this.slider_dot_btn_normal_class;
            dot.addEventListener("click", () => {
                this.slider_counter = i;
                this.update_slider_position();
            });
            this.slider_dots_btn_container.appendChild(dot);
        }
        this.update_active_dot();
    }

    /**
     * UI Sync: Active Dot
     */
    update_active_dot() {
        if (!this.slider_has_dots_btn || !this.slider_dots_btn_container) return;
        const dots = this.slider_dots_btn_container.children;
        Array.from(dots).forEach((dot, idx) => {
            if (idx === this.slider_counter) {
                dot.classList.add(this.slider_dot_btn_active_class);
            } else {
                dot.classList.remove(this.slider_dot_btn_active_class);
            }
        });
    }
}

// --- INITIALIZATION (DOMContentLoaded) ---
document.addEventListener("DOMContentLoaded", () => {
    /**
     * Slider 1: Best of the Week
     */
    const slider1 = new Slider("#best-of-the-week-section", {
        page_language_direction: document.getElementsByTagName("html")[0].getAttribute("dir"),
        slider_external_frame: document.querySelector("#best-of-the-week-section .best-of-the-weak-slider-external-frame"),
        slider_internal_frame: document.querySelector("#best-of-the-week-section .best-of-the-weak-slider-internal-frame"),
        slider_item: document.getElementsByClassName("best-of-the-weak-slider-item"),
        slider_has_dots_btn: true,
        slider_dots_btn_container: document.querySelector("#best-of-the-week-section .slider-btns-dots"),
        slider_dot_btn_active_class: "active-slider-btn-dots",
        slider_dot_btn_normal_class: "slider-btn-dots",
        slider_has_right_left_btns: true,
        slider_LR_btns: document.querySelectorAll("#best-of-the-week-section .slider-btn"),
        make_responsive: true,
        responsive_map: {
            1550: {
                gt: [2, 1, 0.5],
                st: [1, 1, 1.0],
            },
        },
    });

    /**
     * Slider 2: Best Selling
     */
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
            1550: {
                // gt (Greater Than or Equal): [Items Visible, Items to Scroll, Item Width (Decimal)]
                gt: [5, 1, 0.2],
                st: [3, 1, 0.33],
            },
            910: {
                gt: [3, 1, 0.33],
                st: [2, 1, 0.5],
            },
            610: {
                gt: [2, 1, 0.5],
                st: "stop",
            }
        }
    });

    /**
     * Slider 3: Favorite Authors
     */
    const slider3 = new Slider("#favorite-authors-section", {
        page_language_direction: document.getElementsByTagName("html")[0].getAttribute("dir"),
        slider_external_frame: document.querySelector("#favorite-authors-section .favorite-authors-slider-external-frame"),
        slider_internal_frame: document.querySelector("#favorite-authors-section .favorite-authors-slider-internal-frame"),
        slider_item: document.querySelectorAll("#favorite-authors-section .favorite-authors-slider-item"),
        slider_has_dots_btn: false,
        slider_has_right_left_btns: true,
        slider_LR_btns: document.querySelectorAll("#favorite-authors-section .slider-btn"),
        make_responsive: true,
        responsive_map: {
            1550: {
                gt: [5, 1, 0.2],
                st: [4, 1, 0.25],
            },
            910: {
                gt: [4, 1, 0.25],
                st: [2, 1, 0.5],
            },
            610: {
                gt: [2, 1, 0.5],
                st: [1, 1, 1.0],
            },
        }
    });

    /**
     * Slider 4: Biographies
     */
    const slider4 = new Slider("#biographies-books-section", {
        page_language_direction: document.getElementsByTagName("html")[0].getAttribute("dir"),
        slider_external_frame: document.querySelector("#biographies-books-section .biographies-books-slider"),
        slider_internal_frame: document.querySelector("#biographies-books-section .biographies-books-slider-internal-frame"),
        slider_item: document.querySelectorAll("#biographies-books-section .biographies-books-slider-item"),
        slider_has_dots_btn: true,
        slider_dots_btn_container: document.querySelector("#biographies-books-section .slider-btns-dots"),
        slider_dot_btn_active_class: "active-slider-btn-dots",
        slider_dot_btn_normal_class: "slider-btn-dots",
        make_responsive: true,
        responsive_map:{
            1550: {
                gt: [3, 1, 0.33],
                st: [2, 1, 0.5],
            },
            910: {
                gt: [2, 1, 0.5],
                st: [1, 1, 1.0],
            },
        },
    });
});