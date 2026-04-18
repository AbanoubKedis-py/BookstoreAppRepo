
var my_intervale;


function timer(duration,start,diff, minutes,seconds, display) {
    // get the number of seconds that have elapsed since 
    // startTimer() was called
    diff = duration - (((Date.now() - start) / 1000) | 0);

    // does the same job as parseInt truncates the float
    minutes = (diff / 60) | 0;
    seconds = (diff % 60) | 0;

    minutes = minutes < 10 ? "0" + minutes : minutes;
    seconds = seconds < 10 ? "0" + seconds : seconds;

    if (diff > 0) {
        display.textContent = minutes + ":" + seconds; 
    } else {
        // stop the timer when fished
        diff = 0;
        display.textContent = "00" + ":" + "00";
        clearInterval(my_intervale);
    }

};


function startTimer(duration, display) {
    var start = Date.now(),
        diff,
        minutes,
        seconds;
    
    // we don't want to wait a full second before the timer starts
    console.log("some modifications ");
    my_intervale = setInterval(timer, 1000, duration, start, diff, minutes, seconds, display);
    
        
}


window.onload = function () {
    console.log("Here");
    var time_text = document.getElementById("time_otp").innerHTML;
    var regex_for_timer_format = /([0-9][0-9]:[0-9][0-9])/g;
    if(regex_for_timer_format.test(time_text)) {
        time_text = time_text.split(":");
        num_of_min = parseInt(time_text[0]);
        num_of_seconds = parseInt(time_text[1]);
        var duration = (60 * num_of_min) + num_of_seconds, display = document.getElementById("time_otp");
        if (duration > 0) {
            startTimer(duration, display);
        } else {
            display.innerHTML = "00:00";
        }
        startTimer(duration, display);
    } else {
        time_text = document.getElementById("time_otp").innerHTML = "00:00";
    }
    
};


