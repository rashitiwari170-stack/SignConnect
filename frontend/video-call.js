
const localVideo = document.getElementById("localVideo");
const remoteVideo = document.getElementById("remoteVideo");

const joinButton = document.getElementById("joinCall");
const cameraButton = document.getElementById("cameraToggle");
const micButton = document.getElementById("micToggle");
const endButton = document.getElementById("endCall");

const roomInput = document.getElementById("roomId");
const createRoomButton = document.getElementById("createRoom");
const callStatus = document.getElementById("callStatus");

const socket = io("https://signconnect-call.onrender.com");

let localStream = null;
let peerConnection = null;
let roomId = null;
let lastSentGesture = "";
// Generate a unique Room ID
createRoomButton.addEventListener("click", async () => {
    const newRoomId = "SIGN-" + Math.random().toString(36).substring(2, 8).toUpperCase();

    roomInput.value = newRoomId;

    const meetingLink = window.location.origin + window.location.pathname + "?room=" + newRoomId;

    try {
        await navigator.clipboard.writeText(meetingLink);
        callStatus.textContent = "Room created! Meeting link copied.";
    } catch (error) {
        callStatus.textContent = "Room created! Room ID: " + newRoomId;
    }
});
// Automatically fill Room ID from shared link
const urlParams = new URLSearchParams(window.location.search);
const sharedRoomId = urlParams.get("room");

if (sharedRoomId) {
    roomInput.value = sharedRoomId;
    callStatus.textContent = "Room ID loaded. Click Join Call.";
}

window.sendSignTranslation = function(gesture) {
    if (!roomId || !socket.connected || !gesture) return;

    if (gesture === "NO SIGN") {
        lastSentGesture = "";
        return;
    }

    if (gesture !== lastSentGesture) {
        lastSentGesture = gesture;

        socket.emit("translation", {
            roomId: roomId,
            gesture: gesture
        });
    }
};
let aiPredictionTimer = null;
let aiRequestRunning = false;

function startLocalAIPrediction() {
    if (aiPredictionTimer) return;

    const canvas = document.createElement("canvas");
    const context = canvas.getContext("2d");

    aiPredictionTimer = setInterval(async () => {
        if (!localStream || !localVideo.videoWidth || aiRequestRunning) {
            return;
        }

        aiRequestRunning = true;

        try {
            canvas.width = localVideo.videoWidth;
            canvas.height = localVideo.videoHeight;

            context.drawImage(localVideo, 0, 0, canvas.width, canvas.height);

            const image = canvas.toDataURL("image/jpeg");

           const response = await fetch("https://signconnect-1.onrender.com/predict", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ image: image })
            });

            const result = await response.json();

            if (!result.error && result.gesture) {
                const localText = document.getElementById("localTranslation");

                if (localText) {
                    localText.textContent = result.gesture;
                }

                window.sendSignTranslation(result.gesture);
            }
        } catch (error) {
            console.error("AI Prediction Error:", error);
        } finally {
            aiRequestRunning = false;
        }
    }, 700);
}

let cameraEnabled = true;
let micEnabled = true;

const configuration = {
    iceServers: [
        { urls: "stun:stun.l.google.com:19302" }
    ]
};

// Create peer connection
function createPeerConnection() {
    peerConnection = new RTCPeerConnection(configuration);

    localStream.getTracks().forEach(track => {
        peerConnection.addTrack(track, localStream);
    });

    peerConnection.ontrack = (event) => {
        remoteVideo.srcObject = event.streams[0];
        callStatus.textContent = "Connected! Video call is live.";
    };

    peerConnection.onicecandidate = (event) => {
        if (event.candidate) {
            socket.emit("ice-candidate", {
                roomId,
                candidate: event.candidate
            });
        }
    };

    peerConnection.onconnectionstatechange = () => {
        if (peerConnection.connectionState === "connected") {
            callStatus.textContent = "Video call connected.";
        } else if (
            peerConnection.connectionState === "disconnected" ||
            peerConnection.connectionState === "failed"
        ) {
            callStatus.textContent = "Connection interrupted.";
        }
    };
}

// Join room
joinButton.addEventListener("click", async () => {
    roomId = roomInput.value.trim();

    if (!roomId) {
        callStatus.textContent = "Please enter a Room ID.";
        return;
    }

    try {
        callStatus.textContent = "Starting camera...";

        localStream = await navigator.mediaDevices.getUserMedia({
            video: true,
            audio: true
        });

        localVideo.srcObject = localStream;
        startLocalAIPrediction();

        createPeerConnection();

        socket.emit("join-room", roomId);

        joinButton.disabled = true;
        cameraEnabled = true;
        micEnabled = true;

        cameraButton.textContent = "📷 Camera Off";
        micButton.textContent = "🎤 Mute";

        callStatus.textContent =
            "Room joined. Waiting for another user...";

    } catch (error) {
        console.error(error);
        callStatus.textContent = "Error: " + error.message;
    }
});

// Another user joins
socket.on("user-joined", async (userId) => {
    if (userId === socket.id ) return;

    try {
        callStatus.textContent = "Calling other user...";

        const offer = await peerConnection.createOffer();
        await peerConnection.setLocalDescription(offer);

        socket.emit("offer", {
            roomId,
            offer
        });
    } catch (error) {
        console.error("Offer error:", error);
        callStatus.textContent = "Could not start the call.";
    }
});

// Receive offer
socket.on("offer", async (offer) => {
    if (!peerConnection) return;

    try {
        await peerConnection.setRemoteDescription(
            new RTCSessionDescription(offer)
        );

        const answer = await peerConnection.createAnswer();
        await peerConnection.setLocalDescription(answer);

        socket.emit("answer", {
            roomId,
            answer
        });
    } catch (error) {
        console.error("Answer error:", error);
    }
});

// Receive answer
socket.on("answer", async (answer) => {
    if (!peerConnection) return;

    try {
        await peerConnection.setRemoteDescription(
            new RTCSessionDescription(answer)
        );
    } catch (error) {
        console.error("Remote answer error:", error);
    }
});

// Receive ICE candidate
socket.on("ice-candidate", async (candidate) => {
    if (!peerConnection) return;

    try {
        await peerConnection.addIceCandidate(
            new RTCIceCandidate(candidate)
        );
    } catch (error) {
        console.error("ICE error:", error);
    }
});

// Camera ON / OFF
cameraButton.addEventListener("click", () => {
    if (!localStream) {
        callStatus.textContent = "Join the room first.";
        return;
    }

    cameraEnabled = !cameraEnabled;

    localStream.getVideoTracks().forEach(track => {
        track.enabled = cameraEnabled;
    });

    cameraButton.textContent =
        cameraEnabled ? "📷 Camera Off" : "📷 Camera On";
});

// Microphone Mute / Unmute
micButton.addEventListener("click", () => {
    if (!localStream) {
        callStatus.textContent = "Join the room first.";
        return;
    }

    micEnabled = !micEnabled;

    localStream.getAudioTracks().forEach(track => {
        track.enabled = micEnabled;
    });

    micButton.textContent =
        micEnabled ? "🎤 Mute" : "🔇 Unmute";
});

// End call
endButton.addEventListener("click", () => {
    if (localStream) {
        localStream.getTracks().forEach(track => track.stop());
        localStream = null;
    }

    if (peerConnection) {
        peerConnection.close();
        peerConnection = null;
    }

    socket.disconnect();

    localVideo.srcObject = null;
    remoteVideo.srcObject = null;

    cameraEnabled = true;
    micEnabled = true;
    roomId = null;

    joinButton.disabled = false;

    cameraButton.textContent = "📷 Camera Off";
    micButton.textContent = "🎤 Mute";

    callStatus.textContent = "Call ended.";
});
// Receive AI translation from the other user
socket.on("translation", (data) => {
    if (data && data.gesture) {
        document.getElementById("remoteTranslation").textContent =
            data.gesture;
    }
});
