
// Fore the username field
var username_input = document.getElementById("id_username");
var username_correct = document.getElementsByClassName("correct-svg-for-username");
var username_wrong = document.getElementsByClassName("wrong-svg-for-username");

username_input.addEventListener("keyup", function(){
    var username_get_text = username_input.value;
    if (username_get_text.length >= 150) {
        username_wrong[0].classList.remove("display-none");
        username_correct[0].classList.add("display-none");
    } else if (username_get_text.length < 150 && username_get_text.length > 0) {
        username_wrong[0].classList.add("display-none");
        username_correct[0].classList.remove("display-none");
    } else {
        username_wrong[0].classList.remove("display-none");
        username_correct[0].classList.add("display-none");
    }
    // This part check if the special characters in the input contain only those (@/./+/-/_)
    // var regex_pattern = /[.|@|_|+|-]/g;
    var regex_pattern_to_get_special_characters = /[^a-zA-Z0-9]/g;
    var allowed_letters_numbers = /[a-z|A-Z|0-9]/g;
    var get_special_characters_string = username_get_text.match(regex_pattern_to_get_special_characters);
    var convert_to_string = ""
    // Here we extract any special character from the string and path it to convert_to_string
    for (letter in get_special_characters_string) {
        convert_to_string += get_special_characters_string[letter];
    }
    var regex_pattern_allowed = /[.|@|_|+|-]/;
    // if at least one special character exist
    if (convert_to_string != "") {
        // loop to ensure that the only (@/./+/-/_) exists
        for (letter in convert_to_string) {
            if (regex_pattern_allowed.test(convert_to_string[letter])) {
                username_wrong[1].classList.add("display-none");
                username_correct[1].classList.remove("display-none");
            } else {
                username_wrong[1].classList.remove("display-none");
                username_correct[1].classList.add("display-none");
                break;
            }
        }
        
    }
    // if there is no special character but the letters and the numbers exists
    else if(username_get_text != "") {
        if (allowed_letters_numbers.test(username_get_text)) {
            username_wrong[1].classList.add("display-none");
            username_correct[1].classList.remove("display-none");
        } else {
            username_wrong[1].classList.remove("display-none");
            username_correct[1].classList.add("display-none");
        }
    }
    // When the input is empty
    else {
        username_wrong[1].classList.remove("display-none");
        username_correct[1].classList.add("display-none");
    }

    check_password1_input();
    
});
// -----------------------------------------------------

// For first_name field
var first_name_input = document.getElementById("id_first_name");
var first_name_correct = document.getElementsByClassName("correct-svg-for-first-name");
var first_name_wrong = document.getElementsByClassName("wrong-svg-for-first-name");

first_name_input.addEventListener("keyup", function(){
    if (first_name_input.value.length >= 150) {
        first_name_correct[0].classList.add("display-none");
        first_name_wrong[0].classList.remove("display-none");
    }  else if (first_name_input.value.length < 150 && first_name_input.value.length > 0) {
        first_name_correct[0].classList.remove("display-none");
        first_name_wrong[0].classList.add("display-none");
    } else {
        first_name_correct[0].classList.add("display-none");
        first_name_wrong[0].classList.remove("display-none");
    }

    check_password1_input();
});
// -----------------------------------------------------------

// For middle_name filed
var middle_name_input = document.getElementById("id_middle_name");
var middle_name_correct = document.getElementsByClassName("correct-svg-for-middle-name");
var middle_name_wrong = document.getElementsByClassName("wrong-svg-for-middle-name");

middle_name_input.addEventListener("keyup", function(){
    if (middle_name_input.value.length >= 150) {
        middle_name_correct[0].classList.add("display-none");
        middle_name_wrong[0].classList.remove("display-none");
    }  else if (middle_name_input.value.length < 150 && middle_name_input.value.length > 0) {
        middle_name_correct[0].classList.remove("display-none");
        middle_name_wrong[0].classList.add("display-none");
    } else {
        middle_name_correct[0].classList.add("display-none");
        middle_name_wrong[0].classList.remove("display-none");
    }
    check_password1_input();
});

// ------------------------------------------------------------

// For last_name field
var last_name_input = document.getElementById("id_last_name");
var last_name_correct = document.getElementsByClassName("correct-svg-for-last-name");
var last_name_wrong = document.getElementsByClassName("wrong-svg-for-last-name");

last_name_input.addEventListener("keyup", function(){
    if (last_name_input.value.length >= 150) {
        last_name_correct[0].classList.add("display-none");
        last_name_wrong[0].classList.remove("display-none");
    }  else if (last_name_input.value.length < 150 && last_name_input.value.length > 0) {
        last_name_correct[0].classList.remove("display-none");
        last_name_wrong[0].classList.add("display-none");
    } else {
        last_name_correct[0].classList.add("display-none");
        last_name_wrong[0].classList.remove("display-none");
    }
    check_password1_input();
});

// ----------------------------------------------------------------

var email_input = document.getElementById("id_email");
var email_correct = document.getElementsByClassName("correct-svg-for-email");
var email_wrong = document.getElementsByClassName("wrong-svg-for-email");

email_input.addEventListener("keyup", function(){
    if (email_input.value.length >= 150) {
        email_correct[1].classList.add("display-none");
        email_wrong[1].classList.remove("display-none");
    }  else if (email_input.value.length < 150 && email_input.value.length > 0) {
        email_correct[1].classList.remove("display-none");
        email_wrong[1].classList.add("display-none");
    } else {
        email_wrong[1].classList.remove("display-none");
        email_wrong[0].classList.remove("display-none");
        email_correct[1].classList.add("display-none");
        email_correct[0].classList.add("display-none");
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/g;
    if(emailRegex.test(email_input.value)) {
        email_wrong[0].classList.add("display-none");
        email_correct[0].classList.remove("display-none");
        
    } else if (!emailRegex.test(email_input.value)){
        email_wrong[0].classList.remove("display-none");
        email_correct[0].classList.add("display-none");
    } else {
        email_wrong[1].classList.remove("display-none");
        email_wrong[0].classList.remove("display-none");
        email_correct[1].classList.add("display-none");
        email_correct[0].classList.add("display-none");
    }

    check_password1_input();
});

// ----------------------------------------------------

var phone_number_input = document.getElementById("id_phone_number");
var phone_number_correct = document.getElementsByClassName("correct-svg-for-phone-number");
var phone_number_wrong = document.getElementsByClassName("wrong-svg-for-phone-number");

phone_number_input.addEventListener("keyup", function(){
    const verify_phone_regex = /\(?(\+\d{1,})\)?[\s-]?(\d{3})[\s-]?(\d{3})[\s-]?(\d{4})/g;
    if (!verify_phone_regex.test(phone_number_input.value)) {
        phone_number_correct[1].classList.add("display-none");
        phone_number_wrong[1].classList.remove("display-none");
        phone_number_correct[0].classList.add("display-none");
        phone_number_wrong[0].classList.remove("display-none");
    } else if (!verify_phone_regex.test(phone_number_input.value)) {
        phone_number_correct[1].classList.remove("display-none");
        phone_number_wrong[1].classList.add("display-none");
        phone_number_correct[0].classList.remove("display-none");
        phone_number_wrong[0].classList.add("display-none");
    } else {
        phone_number_correct[1].classList.add("display-none");
        phone_number_wrong[1].classList.remove("display-none");
        phone_number_correct[0].classList.add("display-none");
        phone_number_wrong[0].classList.remove("display-none");
    }

});
// --------------------------------------------------------------------------------------------

// For password field
var password1_input = document.getElementById("id_password1");
var password1_correct = document.getElementsByClassName("correct-svg-for-password1");
var password1_wrong = document.getElementsByClassName("wrong-svg-for-password1");



function check_password1_input(){
    let regex_not_contain_personal_info = new RegExp('' + username_input.value + '|' + first_name_input.value + '|' + middle_name_input.value + '|' + last_name_input.value + '|' + email_input.value + '|' + '/' + phone_number_input.value,"gmi");
    console.log(password1_input.value.match(regex_not_contain_personal_info));
    if (!regex_not_contain_personal_info.test(password1_input.value)) {
        password1_correct[0].classList.remove("display-none");
        password1_wrong[0].classList.add("display-none");
    } else {
        password1_correct[0].classList.add("display-none");
        password1_wrong[0].classList.remove("display-none");
    }

    if(password1_input.value.length > 0) {
        password1_correct[2].classList.remove("display-none");
        password1_wrong[2].classList.add("display-none");
    } else {
        password1_wrong[0].classList.remove("display-none");
        password1_wrong[1].classList.remove("display-none");
        password1_wrong[2].classList.remove("display-none");
        password1_wrong[3].classList.remove("display-none");
        password1_correct[0].classList.add("display-none");
        password1_correct[1].classList.add("display-none");
        password1_correct[2].classList.add("display-none");
        password1_correct[3].classList.add("display-none");
    }

    // Regex to verify that the password 8 character, symbol and number
    const password_regex_have_combination = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])(?=.*[#$%^&+=])[A-Za-z\d@$!%*?&#$%^&+=]+$/gim;
    if (password_regex_have_combination.test(password1_input.value)) {
        password1_correct[3].classList.remove("display-none");
        password1_wrong[3].classList.add("display-none");

    } else {
        password1_correct[3].classList.add("display-none");
        password1_wrong[3].classList.remove("display-none");
    }

    if (password1_input.value.length < 8) {
        password1_correct[1].classList.add("display-none");
        password1_wrong[1].classList.remove("display-none");
    } else {
        password1_correct[1].classList.remove("display-none");
        password1_wrong[1].classList.add("display-none");
    }
}
password1_input.addEventListener("keyup", check_password1_input);

// For confirm password field
var password2_input = document.getElementById("id_password2");
var password2_correct = document.getElementsByClassName("correct-svg-for-password2");
var password2_wrong = document.getElementsByClassName("wrong-svg-for-password2");

password2_input.addEventListener("keyup", function(){
    if (password2_input.value.length > 0) {
        if(password2_input.value === password1_input.value) {
            password2_correct[0].classList.remove("display-none");
            password2_wrong[0].classList.add("display-none");
        } else {
            password2_correct[0].classList.add("display-none");
            password2_wrong[0].classList.remove("display-none");
        }
    } else {
        password2_correct[0].classList.add("display-none");
        password2_wrong[0].classList.remove("display-none");
    }
});

// -----------------------------------------------------------------

// agree to the policy checkbox
var policy_checkbox = document.getElementById("id_agree_to_policy");
var submit_button = document.getElementById("id_submit_button");


policy_checkbox.addEventListener("mousedown", function(){
    console.log(policy_checkbox.checked);
    if(!policy_checkbox.checked) {
        submit_button.disabled = false;
    } else {
        submit_button.disabled = true;
    }
});


function display_wrong_if_fields_empty() {
    if(username_input.value.length < 1) {
        username_wrong[0].classList.remove("display-none");
        username_wrong[1].classList.remove("display-none");
    }

    if(first_name_input.value.length < 1) {
        first_name_correct[0].classList.add("display-none");
        first_name_wrong[0].classList.remove("display-none");
    }

    if(middle_name_input.value.length < 1) {
        middle_name_correct[0].classList.add("display-none");
        middle_name_wrong[0].classList.remove("display-none");
    }

    if(last_name_input.value.length < 1) {
        last_name_correct[0].classList.add("display-none");
        last_name_wrong[0].classList.remove("display-none");
    }

    if(email_input.value.length < 1) {
        email_wrong[1].classList.remove("display-none");
        email_wrong[0].classList.remove("display-none");
    }

    if(phone_number_input.value.length < 1) {
        phone_number_wrong[1].classList.remove("display-none");
        phone_number_wrong[0].classList.remove("display-none");
    }

    if (password1_input.value.length < 1) {
        password1_wrong[0].classList.remove("display-none");
        password1_wrong[1].classList.remove("display-none");
        password1_wrong[2].classList.remove("display-none");
        password1_wrong[3].classList.remove("display-none");
        password1_correct[0].classList.add("display-none");
        password1_correct[1].classList.add("display-none");
        password1_correct[2].classList.add("display-none");
        password1_correct[3].classList.add("display-none");
    }

    if (password2_input.value.length < 1) {
        password2_wrong[0].classList.remove("display-none");
        password2_correct[0].classList.add("display-none");
    }

    if(!policy_checkbox.checked) {
        submit_button.disabled = true;
    } else {
        submit_button.disabled = false;
    }
}

window.onload = display_wrong_if_fields_empty();


