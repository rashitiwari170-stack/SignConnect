
// Login Protection
const loggedInUser = localStorage.getItem("signconnectUser");

if (!loggedInUser) {
    window.location.replace("login.html");
}

const video = document.getElementById("video");
const startButton = document.getElementById("startCamera");
const stopButton = document.getElementById("stopCamera");
const cameraStatus = document.getElementById("cameraStatus");

let cameraStream = null;

// Start Camera
startButton.addEventListener("click", async function () {
    try {
        cameraStatus.textContent = "Starting camera...";

        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            throw new Error("Camera API is not available. Open using localhost.");
        }

        cameraStream = await navigator.mediaDevices.getUserMedia({
            video: {
                facingMode: "user",
                width: { ideal: 640 },
                height: { ideal: 480 }
            },
            audio: false
        });

        video.srcObject = cameraStream;
        await video.play();

        video.style.display = "block";
        cameraStatus.textContent = "Camera is running successfully!";

        startButton.disabled = true;
        startPrediction();
    } 
    catch (error) {
        console.error("Camera Error:", error);
        cameraStatus.textContent = "Camera Error: " + error.message;
    }
});

// Stop Camera
stopButton.addEventListener("click", function () {

    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }

    video.srcObject = null;
    video.style.display = "none";

    cameraStatus.textContent = "Camera is stopped.";
    stopPrediction();

    startButton.disabled = false;
});

// AI Sign Language Prediction
const predictionText = document.getElementById("prediction");
const confidenceText = document.getElementById("confidence");

const canvas = document.createElement("canvas");
const context = canvas.getContext("2d");

let predictionTimer = null;
let isPredicting = false;

async function sendFrameToAI() {
    if (!cameraStream || video.readyState < 2 || isPredicting) {
        return;
    }

    isPredicting = true;

    try {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        context.drawImage(video, 0, 0, canvas.width, canvas.height);

        const image = canvas.toDataURL("image/jpeg");

const response = await fetch("https://daniel-jpeg-interior-quantities.trycloudflare.com/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ image: image })
        });

        const result = await response.json();

        if (result.error) {
            confidenceText.textContent = result.error;
        } else {https://massachusetts-door-americans-efficiency.trycloudflare.com/predict
            predictionText.textContent = result.gesture || "NO SIGN";
            confidenceText.textContent =
                "Confidence: " + (result.confidence ?? 0) + "%";
                // Send AI translation to the other user
if (typeof window.sendSignTranslation === "function") {
    window.sendSignTranslation(result.gesture);
}
}
        

    } catch (error) {
        console.error("AI Prediction Error:", error);
        confidenceText.textContent = "AI connection error";
    } finally {
        isPredicting = false;
    }
}

function startPrediction() {
    if (predictionTimer) clearInterval(predictionTimer);
    predictionTimer = setInterval(sendFrameToAI, 500);
}

function stopPrediction() {
    if (predictionTimer) clearInterval(predictionTimer);
    predictionTimer = null;
    predictionText.textContent = "NO SIGN";
    confidenceText.textContent = "Waiting for gesture...";
}
 
// Logout functionality
const logoutBtn = document.getElementById("logoutBtn");

if (logoutBtn) {
    logoutBtn.addEventListener("click", function () {
        localStorage.removeItem("signconnectUser");
        window.location.href = "login.html";
    });
}
