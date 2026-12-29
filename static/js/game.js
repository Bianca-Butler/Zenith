const timerElement = document.getElementById("timer");
const skipForm = document.getElementById("skipForm");

let remainingTime = Number(timerElement.textContent);
const deadline = performance.now() + remainingTime * 1000;


function updateTimer() {
    remainingTime = Math.max(
        0,
        Math.ceil((deadline - performance.now()) / 1000)
    );

    timerElement.textContent = remainingTime;

    if (remainingTime <= 0) {
        clearInterval(countdownInterval);
        skipForm.requestSubmit();
    }
}

const countdownInterval = setInterval(updateTimer, 1000);
updateTimer();