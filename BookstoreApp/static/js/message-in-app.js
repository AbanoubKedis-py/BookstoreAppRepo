

// get the messages class, it will be a dom array so we need to convert it to javascript array
var messages = document.getElementsByClassName("message_body");
var close_message_btn = document
.getElementsByClassName("close-message-btn");
// will store the current index of the message that the mouse cursor is over it
mouse_at_message_index = 0
// this is used to convert the class dome into an array
var array_of_messages = [];

// This function will give to each element an AddEventListener
// The function inside the addEventListener will give pass the value of current index on which the mouse is over, to the mouse_at_message_index
function get_class_and_its_index(item, index) {
    item.addEventListener("mouseover", function() {
        mouse_at_message_index = array_of_messages.indexOf(this);
    });
}

// This function convert the dom array to javascript array
function convert_message_dome_array_to_js_array() {
    for (var i = 0; i < messages.length; i++) {
        array_of_messages.push(messages[i]);
    }

    for (var i = 0; i < close_message_btn.length; i++) {
        close_message_btn[i].addEventListener("click", function(){
            array_of_messages[mouse_at_message_index].classList.add("wipe_message_animation");
            message_to_be_removed = array_of_messages[mouse_at_message_index];
            setTimeout(function() {
                message_to_be_removed.remove();
            }, 600); // animation duration in milliseconds, here it is 2 seconds.
        });
    }

    array_of_messages.forEach(get_class_and_its_index);
}




window.onload = convert_message_dome_array_to_js_array();

