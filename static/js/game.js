// The server validates each deadline. The browser only displays time left.
let submitting = false;
document.addEventListener("submit", event => {
    if (submitting) {
        event.preventDefault();
        return;
    }
    submitting = true;
    document.querySelectorAll(".dock button, #exitDialog button, #openExit").forEach(button => button.disabled = true);
});

window.addEventListener("pageshow", event => {
    if (event.persisted) location.reload();
});

function startCountdown() {
    const timer = document.getElementById("timer");
    const skipForm = document.getElementById("skipForm");
    if (!timer || !skipForm) return;

    const seconds = Number(timer.parentElement.dataset.seconds);
    const navigation = performance.getEntriesByType("navigation")[0];
    const deadline = (navigation?.responseStart || performance.now()) + seconds * 1000;

    function tick() {
        if (submitting) return;
        const remaining = Math.max(0, deadline - performance.now());
        timer.textContent = Math.ceil(remaining / 1000);
        if (remaining > 0) {
            setTimeout(tick, Math.min(remaining, 100));
        } else {
            skipForm.requestSubmit();
        }
    }
    tick();
}

function displayMountain() {
    const scene = document.querySelector(".landscape");
    const marker = document.getElementById("elevation-marker");
    const counter = document.getElementById("elevation");
    const advance = document.querySelector(".advance button");
    if (!scene || !marker || !counter) return;

    const summit = Number(marker.dataset.mountainHeight);
    const target = Number(marker.dataset.elevation);
    const previous = Number(scene.dataset.previous);
    const gain = target - previous;

    function draw(elevation) {
        const progress = Math.max(0, Math.min(1, elevation / summit));
        counter.textContent = Math.round(elevation);
        marker.style.bottom = progress * 100 + "%";
        scene.style.setProperty("--progress", progress);
        scene.style.setProperty("--rise", (1 - progress) * 7 + "dvh");
    }

    const navigation = performance.getEntriesByType("navigation")[0];
    if (!advance || !(gain > 0) || navigation?.type !== "navigate" ||
        matchMedia("(prefers-reduced-motion: reduce)").matches) {
        draw(target);
        return;
    }

    const duration = 1500 + Math.min(1000, gain * 2);
    let start;
    advance.disabled = true;
    scene.classList.add("ascending");
    draw(previous);

    function climb(now) {
        start ??= now;
        const fraction = Math.max(0, Math.min(1, (now - start) / duration));
        const eased = fraction * fraction * (3 - 2 * fraction);
        draw(previous + gain * eased);
        if (fraction < 1) {
            requestAnimationFrame(climb);
        } else {
            scene.classList.remove("ascending");
            advance.disabled = false;
        }
    }
    requestAnimationFrame(climb);
}

function setupExitDialog() {
    const dialog = document.getElementById("exitDialog");
    const home = document.getElementById("openExit");
    if (!dialog || !home) return;

    home.addEventListener("click", () => dialog.showModal());
    document.getElementById("cancelExit").addEventListener("click", () => dialog.close());
    dialog.addEventListener("close", () => home.focus());
}

displayMountain();
document.querySelector(".landscape")?.classList.add("positioned");
setupExitDialog();
startCountdown();
