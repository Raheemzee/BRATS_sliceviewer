let views = {};
let idx = { axial: 0, sagittal: 0, coronal: 0 };

let showSeg = true;
let playing = false;
let lastTime = 0;


// ----------------
// Upload + preload
// ----------------
function upload() {
    let files = document.getElementById("fileInput").files;
    let formData = new FormData();

    for (let f of files) formData.append("files", f);

    fetch("/upload", { method: "POST", body: formData })
    .then(r => r.json())
    .then(data => {
        if (data.error) return alert(data.error);

        views = data;

        preloadImages();
        renderAll();
    });
}


// ----------------
// Preload images
// ----------------
function preloadImages() {
    ["axial","sagittal","coronal"].forEach(v => {
        views[v].overlay.forEach(src => new Image().src = src);
        views[v].plain.forEach(src => new Image().src = src);
    });
}


// ----------------
// Get slice
// ----------------
function getSlice(v) {
    let i = idx[v];
    return showSeg ? views[v].overlay[i] : views[v].plain[i];
}


// ----------------
// Render (FAST)
// ----------------
function renderAll() {
    document.getElementById("axialImg").src = getSlice("axial");
    document.getElementById("sagittalImg").src = getSlice("sagittal");
    document.getElementById("coronalImg").src = getSlice("coronal");

    updateBrightness();
}


// ----------------
// Brightness
// ----------------
function updateBrightness() {
    let val = document.getElementById("brightness").value;

    ["axialImg","sagittalImg","coronalImg"].forEach(id => {
        document.getElementById(id).style.filter = `brightness(${val}%)`;
    });
}


// ----------------
// Toggle seg
// ----------------
function toggleSeg() {
    showSeg = document.getElementById("toggleSeg").checked;
    renderAll();
}


// ----------------
// SMOOTH PLAY (ALL)
// ----------------
function togglePlay() {
    playing = !playing;
    if (playing) requestAnimationFrame(loop);
}

function loop(time) {
    if (!playing) return;

    let speed = document.getElementById("speed").value;

    if (time - lastTime > speed) {
        lastTime = time;

        ["axial","sagittal","coronal"].forEach(v => {
            idx[v]++;
            if (idx[v] >= views[v].overlay.length) idx[v] = 0;
        });

        renderAll();
    }

    requestAnimationFrame(loop);
}


// ----------------
// DOWNLOAD
// ----------------
function downloadSlice(view) {
    let src = getSlice(view);

    let a = document.createElement("a");
    a.href = src;
    a.download = `${view}_slice.png`;
    a.click();
}