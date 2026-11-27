var hands = {
    open: '<rect x="56" y="20" width="20" height="84" rx="10"/><rect x="80" y="10" width="21" height="94" rx="10.5"/><rect x="105" y="22" width="20" height="82" rx="10"/><rect x="129" y="46" width="18" height="58" rx="9"/><rect x="44" y="64" width="22" height="58" rx="11" transform="rotate(-38 55 122)"/><path d="M50 96h86q8 0 8 8v38q0 34-34 34H76q-34 0-34-34v-38q0-8 8-8z"/>',
    index: '<rect x="56" y="20" width="20" height="84" rx="10"/><rect x="80" y="80" width="21" height="24" rx="9"/><rect x="104" y="84" width="20" height="20" rx="9"/><rect x="127" y="88" width="18" height="16" rx="8"/><path d="M60 122c-16-6-24-22-22-38 1-8 8-12 14-8 8 6 10 22 12 40z"/><path d="M50 96h86q8 0 8 8v38q0 34-34 34H76q-34 0-34-34v-38q0-8 8-8z"/>',
    two: '<rect x="56" y="20" width="20" height="84" rx="10"/><rect x="80" y="14" width="21" height="90" rx="10.5"/><rect x="104" y="84" width="20" height="20" rx="9"/><rect x="127" y="88" width="18" height="16" rx="8"/><rect x="44" y="76" width="22" height="50" rx="11" transform="rotate(-50 55 126)"/><path d="M50 96h86q8 0 8 8v38q0 34-34 34H76q-34 0-34-34v-38q0-8 8-8z"/>',
    double: '<rect x="56" y="20" width="20" height="84" rx="10"/><rect x="80" y="80" width="21" height="24" rx="9"/><rect x="104" y="84" width="20" height="20" rx="9"/><rect x="127" y="88" width="18" height="16" rx="8"/><path d="M60 122c-16-6-24-22-22-38 1-8 8-12 14-8 8 6 10 22 12 40z"/><path d="M50 96h86q8 0 8 8v38q0 34-34 34H76q-34 0-34-34v-38q0-8 8-8z"/><circle class="ring" cx="90" cy="24" r="14"/><circle class="ring" cx="90" cy="24" r="6"/>',
    scroll: '<rect x="56" y="20" width="20" height="84" rx="10"/><rect x="80" y="14" width="21" height="90" rx="10.5"/><rect x="104" y="84" width="20" height="20" rx="9"/><rect x="127" y="88" width="18" height="16" rx="8"/><rect x="44" y="76" width="22" height="50" rx="11" transform="rotate(-50 55 126)"/><path d="M50 96h86q8 0 8 8v38q0 34-34 34H76q-34 0-34-34v-38q0-8 8-8z"/><path class="ring" d="M148 60V42m0 0-5 5m5-5 5 5"/><path class="ring" d="M148 78v12m0 0-5-5m5 5 5-5"/>',
    pinch: '<rect x="96" y="18" width="22" height="100" rx="11" transform="rotate(-2 107 68)"/><rect x="118" y="34" width="20" height="84" rx="10"/><rect x="138" y="60" width="17" height="58" rx="8.5"/><path d="M94 80c-24 4-40 24-38 46 1 12 10 18 20 14 12-4 18-20 22-38z"/><path d="M50 118c-12-14-12-34-2-44 6-6 15-4 18 4 4 12 0 30-4 46z"/><path d="M60 108h88q8 0 8 8v22q0 28-28 28H84q-26 0-26-28z"/>'
};

var names = {
    open: "Open palm",
    index: "Index finger",
    two: "Two-finger tap",
    double: "Index double tap",
    scroll: "Two-finger scroll",
    pinch: "Pinch and hold"
};

function drawHand(el) {
    var kind = el.getAttribute("data-hand");
    el.innerHTML = '<svg viewBox="0 0 170 200"><g class="art">' + hands[kind] + '</g></svg>';
}

document.querySelectorAll("[data-hand]").forEach(drawHand);

document.querySelectorAll(".sidebar nav button").forEach(function (btn) {
    btn.onclick = function () {
        var page = btn.getAttribute("data-page");
        document.querySelectorAll(".sidebar nav button").forEach(function (b) {
            b.classList.toggle("active", b === btn);
        });
        document.querySelectorAll(".page").forEach(function (p) {
            p.classList.toggle("active", p.id === page);
        });
    };
});

var toast = document.getElementById("toast");
var toastTimer;

function showToast(text) {
    toast.textContent = text;
    toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
        toast.classList.remove("show");
    }, 2500);
}

var startBtn = document.getElementById("startBtn");
var pauseBtn = document.getElementById("pauseBtn");
var stopBtn = document.getElementById("stopBtn");
var camera = document.getElementById("camera");
var pill = document.getElementById("pill");

function setState(state) {
    var running = state === "running";
    var paused = state === "paused";

    camera.classList.toggle("on", running);
    document.getElementById("cameraTitle").textContent = running ? "Tracking your hand" : paused ? "Tracking paused" : "No camera signal";
    document.getElementById("cameraText").textContent = running ? "Simulated preview — the Python backend is not connected yet." : paused ? "Press Start Tracking to continue." : "The live webcam feed appears here when tracking starts.";
    document.getElementById("cameraTag").textContent = running ? "Camera connected (demo)" : paused ? "Camera paused" : "Camera not connected";

    pill.textContent = running ? "Tracking active" : paused ? "Tracking paused" : "Tracking stopped";
    pill.classList.toggle("on", running);

    startBtn.disabled = running;
    pauseBtn.disabled = !running;

    document.getElementById("stCamera").textContent = running || paused ? "Connected" : "Disconnected";
    document.getElementById("stHand").textContent = running ? "Active" : "Waiting";
    document.getElementById("stGesture").textContent = running ? "Open palm" : "None";
    document.getElementById("stMouse").textContent = running ? "Enabled" : "Disabled";

    document.querySelectorAll(".status b").forEach(function (b) {
        b.classList.toggle("on", b.textContent === "Connected" || b.textContent === "Active" || b.textContent === "Enabled");
    });
}

startBtn.onclick = function () {
    setState("running");
    showToast("Tracking started (demo preview).");
};

pauseBtn.onclick = function () {
    setState("paused");
    showToast("Tracking paused.");
};

stopBtn.onclick = function () {
    setState("stopped");
    showToast("Emergency stop — mouse control disabled.");
};

setState("stopped");

var modal = document.getElementById("modal");
var currentRow = null;

document.querySelectorAll(".edit").forEach(function (btn) {
    btn.onclick = function () {
        currentRow = btn.closest("li");
        document.getElementById("modalTitle").textContent = "Gesture for " + currentRow.querySelector("h3").textContent;
        var picked = currentRow.getAttribute("data-gesture");
        document.querySelectorAll('input[name="gesture"]').forEach(function (input) {
            input.checked = input.value === picked;
        });
        modal.hidden = false;
    };
});

document.getElementById("cancel").onclick = function () {
    modal.hidden = true;
};

document.getElementById("save").onclick = function () {
    var picked = document.querySelector('input[name="gesture"]:checked');
    if (!picked || !currentRow) return;

    currentRow.setAttribute("data-gesture", picked.value);
    currentRow.querySelector("p").textContent = names[picked.value];

    var thumb = currentRow.querySelector(".thumb");
    thumb.setAttribute("data-hand", picked.value);
    drawHand(thumb);

    modal.hidden = true;
    showToast("Gesture saved.");
};

var defaults = ["open", "index", "two", "double", "scroll", "pinch"];

document.getElementById("restore").onclick = function () {
    document.querySelectorAll("#gestures li").forEach(function (row, i) {
        row.setAttribute("data-gesture", defaults[i]);
        row.querySelector("p").textContent = names[defaults[i]];
        var thumb = row.querySelector(".thumb");
        thumb.setAttribute("data-hand", defaults[i]);
        drawHand(thumb);
    });
    showToast("Default gestures restored.");
};

var sens = document.getElementById("sens");
var recog = document.getElementById("recog");

sens.oninput = function () {
    document.getElementById("sensOut").textContent = sens.value;
};

recog.oninput = function () {
    document.getElementById("recogOut").textContent = recog.value;
};

document.getElementById("settingsForm").onsubmit = function (event) {
    event.preventDefault();
    showToast("Settings saved.");
};
