
const express = require("express");
const http = require("http");
const { Server } = require("socket.io");
const path = require("path");

const app = express();
const mysql = require("mysql2/promise");
const bcrypt = require("bcryptjs");
const db = mysql.createPool({
    host: process.env.DB_HOST,
    user: process.env.DB_USER,
    password: process.env.DB_PASSWORD,
    database: process.env.DB_NAME,
    waitForConnections: true,
    connectionLimit: 10,
    queueLimit: 0
});
const server = http.createServer(app);

const io = new Server(server, {
    cors: {
        origin: "*",
        methods: ["GET", "POST"]
    }
});

// Test MySQL connection
app.get("/test-db", async (req, res) => {
    try {
        const connection = await db.getConnection();
        connection.release();
        res.send("MySQL Connected Successfully!");
    } catch (error) {
        console.error("Database Error:", error);
        res.status(500).send("MySQL Connection Failed");
    }
});

// Serve frontend files
app.use(express.static(path.join(__dirname, "frontend")));

// Home page
app.get("/", (req, res) => {
    res.sendFile(path.join(__dirname, "frontend", "index.html"));
});

// Video call signaling
io.on("connection", (socket) => {
    console.log("User connected:", socket.id);

    socket.on("join-room", (roomId) => {
        socket.join(roomId);
        socket.to(roomId).emit("user-joined", socket.id);
    });

    socket.on("offer", (data) => {
        socket.to(data.roomId).emit("offer", data.offer);
    });

    socket.on("answer", (data) => {
        socket.to(data.roomId).emit("answer", data.answer);
    });

    socket.on("ice-candidate", (data) => {
        socket.to(data.roomId).emit("ice-candidate", data.candidate);
    });
    // Relay AI translation to the other user
socket.on("translation", (data) => {
    console.log("Translation received:", data);
    if (!data || !data.roomId || !data.gesture) return;

    socket.to(data.roomId).emit("translation", {
        gesture: data.gesture
    });
});

    socket.on("disconnect", () => {
        console.log("User disconnected:", socket.id);
    });
});

const PORT = process.env.PORT || 3000;

server.listen(PORT, () => {
    console.log(`SignConnect server running at http://localhost:${PORT}`);
});
