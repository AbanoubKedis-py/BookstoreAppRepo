console.log("js connected");
function open_modal(id) {
    console.log("modal id: " + id);
    let get_open_modal_checkbox = document.getElementById("modal-check-" + id);
    let get_close_modal_btn_1 = document.getElementById("close-modal-btn-1-" + id);
    let get_close_modal_btn_2 = document.getElementById("close-modal-btn-2-" + id);
    get_open_modal_checkbox.checked = true;
    get_close_modal_btn_1.classList.add("span-style-modal-open");

    get_close_modal_btn_1.addEventListener("mousedown", function () {
        get_open_modal_checkbox.checked = false;
        get_close_modal_btn_1.classList.remove("span-style-modal-open");
    });
    get_close_modal_btn_2.addEventListener("click", function () {
        get_open_modal_checkbox.checked = false;
        get_close_modal_btn_1.classList.remove("span-style-modal-open");

    });

    // functionality

}


