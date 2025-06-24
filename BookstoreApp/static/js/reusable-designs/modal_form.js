function controlHTMXSWAP(id_target, modal_id) {
    /*
    This function will be used to do the following:
    -----------------------------------------------
    1. The function is called from the modal internal code that is sent by the backend ex (user_add_address)
    2. The function is a control function to check if the modal pop up form submit dose not have any errors (is valid form)
    3. The function use the htmx event before swap that swap the content when the request is sent
    4. id_target is the parameter that used to identify the element targeted by the htmx 
    5. modal_id is the parameter that is used to identify each modal pop up in case of multi modal in the same page
    */

    // here is the event used
    document.addEventListener("htmx:beforeSwap", function (e) {
        //This the condition used to check if the response of the submitted form is valid or not
        // The first parte check if the targeted element to be swapped exists, the second part check if the returned html dose not have class of error list 
        if (e.detail.target.id.localeCompare(id_target) == 0 && e.detail.xhr.response.search("class='error-list'") != -1) {
            // condition true so:
            // the modal pop up will be closed
            document.getElementById("modal-check-" + modal_id).checked = false;
            // the hole page will be reloaded to display the new element created
            location.reload();
        } else {
            // condition false so:
            // the page loader will be closed to allow to the use to see the error on the modal page
            // the time out used to give the browser the time need to execute the code without error
            setTimeout(function () {
                document.querySelector(".loader-container").classList.add("display-none");
            }, 200);
        }
    });
}