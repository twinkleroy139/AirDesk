let authToken = "";
let ws = null;
let lastX = 0, lastY = 0;

async function login() {
    const user = document.getElementById("username").value;
    const pass = document.getElementById("password").value;
    const errEl = document.getElementById("login-err");

    try {
        const res = await fetch("/api/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username: user, password: pass })
        });
        const data = await res.json();
        
        if (res.ok) {
            authToken = data.access_token;
            document.getElementById("login-screen").classList.add("hidden");
            document.getElementById("dashboard").classList.remove("hidden");
            initWebSocket();
        } else {
            errEl.innerText = data.detail || "Login failed";
        }
    } catch (e) {
        errEl.innerText = "Server connection error";
    }
}

function initWebSocket() {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${protocol}//${window.location.host}/ws/control?token=${authToken}`;
    
    ws = new WebSocket(wsUrl);
    
    ws.onopen = () => {
        document.getElementById("status-badge").innerText = "Connected";
        document.getElementById("status-badge").className = "badge connected";
        requestFrame();
    };

    ws.onmessage = (event) => {
        if (event.data instanceof Blob) {
            const url = URL.createObjectURL(event.data);
            const img = document.getElementById("screen-stream");
            img.onload = () => URL.revokeObjectURL(url);
            img.src = url;
            
            // Loop frame request for video stream
            setTimeout(requestFrame, 100);
        }
    };

    ws.onclose = () => {
        document.getElementById("status-badge").innerText = "Disconnected";
        document.getElementById("status-badge").className = "badge disconnected";
    };
}

function requestFrame() {
    if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: "request_frame" }));
    }
}

// --- Touchpad Controls ---
const pad = document.getElementById("touchpad");
pad.addEventListener("touchstart", (e) => {
    lastX = e.touches[0].clientX;
    lastY = e.touches[0].clientY;
});

pad.addEventListener("touchmove", (e) => {
    e.preventDefault();
    const dx = e.touches[0].clientX - lastX;
    const dy = e.touches[0].clientY - lastY;
    lastX = e.touches[0].clientX;
    lastY = e.touches[0].clientY;

    if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: "mousemove", dx: dx * 2, dy: dy * 2 }));
    }
});

function sendMouseClick(btn) {
    if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: "click", button: btn }));
    }
}

function sendText() {
    const input = document.getElementById("text-input");
    if (ws && ws.readyState === WebSocket.OPEN && input.value) {
        ws.send(JSON.stringify({ type: "type_text", text: input.value }));
        input.value = "";
    }
}

// --- Tab Switching ---
function switchTab(tabName) {
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));
    
    event.target.classList.add("active");
    document.getElementById(`tab-${tabName}`).classList.add("active");
    if (tabName === "files") loadFiles();
}

// --- System Actions ---
async function triggerSystemCmd(action) {
    if (!confirm(`Are you sure you want to perform: ${action}?`)) return;
    await fetch(`/api/system/${action}`, {
        method: "POST",
        headers: { "Authorization": `Bearer ${authToken}` }
    });
}

// --- File Explorer ---
async function loadFiles() {
    const path = document.getElementById("current-dir").value;
    const res = await fetch(`/api/files?path=${encodeURIComponent(path)}`, {
        headers: { "Authorization": `Bearer ${authToken}` }
    });
    const data = await res.json();
    const list = document.getElementById("file-list");
    list.innerHTML = "";

    if (data.items) {
        data.items.forEach(item => {
            const li = document.createElement("li");
            li.innerHTML = `<span>${item.is_dir ? "📁" : "📄"} ${item.name}</span> <span>${item.is_dir ? "DIR" : (item.size / 1024).toFixed(1) + " KB"}</span>`;
            if (item.is_dir) {
                li.onclick = () => {
                    document.getElementById("current-dir").value = item.path;
                    loadFiles();
                };
            }
            list.appendChild(li);
        });
    }
}