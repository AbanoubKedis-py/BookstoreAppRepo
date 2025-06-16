window.addEventListener("DOMContentLoaded", function(){
    let get_open_modal_btn = this.document.getElementsByClassName("modal-open-btn");
    let get_open_modal_checkbox =  this.document.getElementsByClassName("modal-btn");
    let get_close_modal_btn_1 = this.document.getElementsByClassName("close-modal-btn-1");
    let get_close_modal_btn_2 = this.document.getElementsByClassName("close-modal-btn-2");
    for (let i = 0; i < get_open_modal_btn.length; i++) {
        get_open_modal_btn[i].addEventListener("click", function(){
            get_open_modal_checkbox[i].checked = true;
            get_close_modal_btn_1[i].classList.add("span-style-modal-open");
        });
        get_close_modal_btn_1[i].addEventListener("mousedown", function(){
            get_open_modal_checkbox[i].checked = false;
            get_close_modal_btn_1[i].classList.remove("span-style-modal-open");
            console.log("close btn1 clicked");
        });
        get_close_modal_btn_2[i].addEventListener("click", function(){
            get_open_modal_checkbox[i].checked = false;
            get_close_modal_btn_1[i].classList.remove("span-style-modal-open");
        });

    }
})