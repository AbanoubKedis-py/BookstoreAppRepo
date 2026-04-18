class Slider {
    constructor(selector, options = {}) {
        this.sliderContainer = document.querySelector(selector);
        if (!this.sliderContainer) {
            console.error(`Slider container not found for selector: ${selector}`);
            return;
        }

        this.sliderWrapper = this.sliderContainer.querySelector('.slider-wrapper');
        this.slides = Array.from(this.sliderWrapper.querySelectorAll('.slide'));
        this.currentSlideIndex = 0;
        this.totalSlides = this.slides.length;
        this.intervalId = null;

        // Default options
        this.options = {
            autoplay: options.autoplay !== undefined ? options.autoplay : true,
            autoplayInterval: options.autoplayInterval || 3000, // 3 seconds
            showArrows: options.showArrows !== undefined ? options.showArrows : true,
            showDots: options.showDots !== undefined ? options.showDots : true,
            loop: options.loop !== undefined ? options.loop : true, // Enable/disable looping
            swipe: options.swipe !== undefined ? options.swipe : true, // Enable/disable swipe gestures
        };

        this.init();
    }

    init() {
        if (this.totalSlides === 0) {
            console.warn('No slides found in the slider.');
            return;
        }

        this.createNavigation();
        this.updateSliderPosition();
        this.updateActiveDot();
        this.addEventListeners();

        if (this.options.autoplay) {
            this.startAutoplay();
        }
    }

    createNavigation() {
        // Create Arrows
        if (this.options.showArrows) {
            const leftArrow = document.createElement('button');
            leftArrow.classList.add('slider-arrow', 'left');
            leftArrow.innerHTML = '&lsaquo;'; // Left angle bracket
            this.sliderContainer.appendChild(leftArrow);
            this.leftArrow = leftArrow;

            const rightArrow = document.createElement('button');
            rightArrow.classList.add('slider-arrow', 'right');
            rightArrow.innerHTML = '&rsaquo;'; // Right angle bracket
            this.sliderContainer.appendChild(rightArrow);
            this.rightArrow = rightArrow;
        }

        // Create Dots
        if (this.options.showDots) {
            const dotsContainer = document.createElement('div');
            dotsContainer.classList.add('slider-dots');
            this.dots = [];
            for (let i = 0; i < this.totalSlides; i++) {
                const dot = document.createElement('span');
                dot.classList.add('dot');
                dot.dataset.index = i;
                dotsContainer.appendChild(dot);
                this.dots.push(dot);
            }
            this.sliderContainer.appendChild(dotsContainer);
        }
    }

    addEventListeners() {
        if (this.leftArrow) {
            this.leftArrow.addEventListener('click', () => this.prevSlide());
        }
        if (this.rightArrow) {
            this.rightArrow.addEventListener('click', () => this.nextSlide());
        }
        if (this.dots) {
            this.dots.forEach(dot => {
                dot.addEventListener('click', (e) => {
                    const index = parseInt(e.target.dataset.index);
                    this.goToSlide(index);
                });
            });
        }

        // Optional: Pause autoplay on hover
        if (this.options.autoplay) {
            this.sliderContainer.addEventListener('mouseenter', () => this.stopAutoplay());
            this.sliderContainer.addEventListener('mouseleave', () => this.startAutoplay());
        }

        // Handle resize for potential recalculations (though min-width: 100% handles most cases)
        window.addEventListener('resize', () => {
            this.updateSliderPosition(); // Ensure correct positioning after resize
        });

        // Swipe functionality
        if (this.options.swipe) {
            let startX;
            let isDragging = false;

            this.sliderWrapper.addEventListener('mousedown', (e) => {
                startX = e.clientX;
                isDragging = true;
                this.sliderWrapper.style.transition = 'none'; // Disable transition during drag
            });

            this.sliderWrapper.addEventListener('mousemove', (e) => {
                if (!isDragging) return;
                const currentX = e.clientX;
                const diffX = currentX - startX;
                this.sliderWrapper.style.transform = `translateX(${diffX - (this.currentSlideIndex * 100)}%)`;
            });

            this.sliderWrapper.addEventListener('mouseup', (e) => {
                if (!isDragging) return;
                isDragging = false;
                this.sliderWrapper.style.transition = 'transform 0.5s ease-in-out'; // Re-enable transition

                const endX = e.clientX;
                const diffX = endX - startX;
                const threshold = this.sliderContainer.offsetWidth / 4; // Swipe threshold

                if (diffX > threshold) {
                    this.prevSlide();
                } else if (diffX < -threshold) {
                    this.nextSlide();
                } else {
                    this.updateSliderPosition(); // Snap back if not enough swipe
                }
            });

            this.sliderWrapper.addEventListener('mouseleave', () => {
                // If mouse leaves while dragging, snap back
                if (isDragging) {
                    isDragging = false;
                    this.sliderWrapper.style.transition = 'transform 0.5s ease-in-out';
                    this.updateSliderPosition();
                }
            });

            // Touch events for mobile
            this.sliderWrapper.addEventListener('touchstart', (e) => {
                startX = e.touches[0].clientX;
                isDragging = true;
                this.sliderWrapper.style.transition = 'none';
            });

            this.sliderWrapper.addEventListener('touchmove', (e) => {
                if (!isDragging) return;
                const currentX = e.touches[0].clientX;
                const diffX = currentX - startX;
                this.sliderWrapper.style.transform = `translateX(${diffX - (this.currentSlideIndex * 100)}%)`;
            });

            this.sliderWrapper.addEventListener('touchend', (e) => {
                if (!isDragging) return;
                isDragging = false;
                this.sliderWrapper.style.transition = 'transform 0.5s ease-in-out';

                const endX = e.changedTouches[0].clientX;
                const diffX = endX - startX;
                const threshold = this.sliderContainer.offsetWidth / 4;

                if (diffX > threshold) {
                    this.prevSlide();
                } else if (diffX < -threshold) {
                    this.nextSlide();
                } else {
                    this.updateSliderPosition();
                }
            });
        }
    }

    goToSlide(index) {
        if (index < 0 || index >= this.totalSlides) {
            if (this.options.loop) {
                this.currentSlideIndex = (index < 0) ? this.totalSlides - 1 : 0;
            } else {
                return; // Do nothing if not looping and out of bounds
            }
        } else {
            this.currentSlideIndex = index;
        }
        this.updateSliderPosition();
        this.updateActiveDot();
    }

    nextSlide() {
        this.goToSlide(this.currentSlideIndex + 1);
    }

    prevSlide() {
        this.goToSlide(this.currentSlideIndex - 1);
    }

    updateSliderPosition() {
        // Moves the slider-wrapper by a percentage
        this.sliderWrapper.style.transform = `translateX(-${this.currentSlideIndex * 100}%)`;
    }

    updateActiveDot() {
        if (this.dots) {
            this.dots.forEach((dot, index) => {
                if (index === this.currentSlideIndex) {
                    dot.classList.add('active');
                } else {
                    dot.classList.remove('active');
                }
            });
        }
    }

    startAutoplay() {
        if (this.intervalId) {
            this.stopAutoplay(); // Clear any existing interval first
        }
        this.intervalId = setInterval(() => {
            this.nextSlide();
        }, this.options.autoplayInterval);
    }

    stopAutoplay() {
        clearInterval(this.intervalId);
        this.intervalId = null;
    }
}

// Initialize sliders when the DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    // Example 1: Hero Slider with default options (autoplay, arrows, dots)
    const heroSlider = new Slider('#hero-slider', {
        autoplay: true,
        autoplayInterval: 4000, // 4 seconds
        showArrows: true,
        showDots: true,
        loop: true,
        swipe: true
    });

    // Example 2: Product Slider without autoplay and arrows, but with dots
    const productSlider = new Slider('#product-slider', {
        autoplay: false,
        showArrows: false,
        showDots: true,
        loop: false, // This slider won't loop
        swipe: true
    });

    // You can also add more sliders:
    // const anotherSlider = new Slider('#another-slider-id', { /* options */ });
});