// ====== FORCE PAGE FOCUS ======
window.addEventListener("load", () => {
    document.body.focus();
});

// ====== SPEECH API SETUP ======
const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

if (!SpeechRecognition) {
    alert("Speech Recognition not supported. Use Chrome or Edge.");
}

const recognition = new SpeechRecognition();
recognition.lang = "en-US";
recognition.continuous = false;
recognition.interimResults = false;

// ====== UI ELEMENTS ======
const statusEl = document.getElementById("status");
const speechBox = document.getElementById("speechText");
const replyBox = document.getElementById("agentResponse");

// ====== STATE ======
let isListening = false;

// ====== STATUS HELPER ======
function setStatus(text) {
    statusEl.textContent = text.toUpperCase();
    console.log("STATUS:", text);
}

// ====== KEY HANDLERS ======
document.addEventListener("keydown", (e) => {
    if (e.code === "Space" && !isListening) {
        e.preventDefault();
        e.stopPropagation();

        try {
            recognition.start();
            isListening = true;
            setStatus("Listening");
            console.log("🎤 START");
        } catch (err) {
            console.error("Start failed:", err);
        }
    }
});

document.addEventListener("keyup", (e) => {
    if (e.code === "Space" && isListening) {
        e.preventDefault();
        e.stopPropagation();

        recognition.stop();
        isListening = false;
        setStatus("Processing");
        console.log("🛑 STOP");
    }
});

// ====== SPEECH EVENTS ======
recognition.onstart = () => {
    console.log("Recognition started");
};

recognition.onresult = (event) => {
    const text = event.results[0][0].transcript;
    speechBox.value = text;
    setStatus("Processing");
    sendToBackend(text);
};

recognition.onerror = (event) => {
    console.error("Speech error:", event.error);
    setStatus("Error");
    isListening = false;
};

recognition.onend = () => {
    console.log("Recognition ended");
};

// ====== NETWORKING ======
function sendToBackend(text) {
    // Advanced Intent Handling
    // fetch("http://localhost:8000/agent", { // OLD LOCALHOST
    fetch("/agent", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "Bypass-Tunnel-Reminder": "true"
        },
        body: JSON.stringify({ message: text })
    })
        .then(res => {
            if (!res.ok) throw new Error("Backend error");
            return res.json();
        })
        .then(data => {
            console.log("AGENT RESPONSE:", data);

            // Handle Intents
            if (data.type === "OPEN_URL") {
                window.open(data.url, "_blank");
                replyBox.value = data.reply + "\n(Opened: " + data.url + ")";
            }
            else if (data.type === "SYSTEM_ACTION") {
                replyBox.value = data.reply + "\n[System Action: " + data.action + "]";
            }
            else if (data.type === "CHAT" || data.type === "CLARIFY" || data.type === "UNSAFE") {
                replyBox.value = data.reply;
            }
            else {
                replyBox.value = data.reply || "Unknown response type.";
            }

            setStatus("Idle");
        })
        .catch(err => {
            console.error("Agent error:", err);
            replyBox.value = "Agent backend not responding.";
            setStatus("Error");
        });
}
