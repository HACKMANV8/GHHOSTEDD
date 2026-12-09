import { createServer } from "http";
import cors from "cors";
import dotenv from "dotenv";
import express from "express";
import { Server } from "socket.io";

import connectToMongoDB from "./config/db.js";
import authRoutes from "./routes/authRoutes.js";
import missionRoutes from "./routes/missionRoutes.js";
import nodeRoutes from "./routes/nodeRoutes.js";
import { setupSocketHandlers } from "./socket/socketHandler.js";

dotenv.config();

const app = express();
const FRONTEND_ORIGIN = process.env.FRONTEND_ORIGIN || "http://localhost:3000";
const PORT = process.env.PORT || 4000;

const server = createServer(app);
const io = new Server(server, {
  cors: {
    origin: FRONTEND_ORIGIN,
    methods: ["GET", "POST"],
    credentials: true,
  },
});

connectToMongoDB();

app.use(
  cors({
    origin: FRONTEND_ORIGIN,
    credentials: true,
  })
);
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

app.use("/api/auth", authRoutes);
app.use("/api", nodeRoutes(io));
app.use("/api", missionRoutes);

io.on("connection", (socket) => {
  console.log("[SOCKET] Client connected:", socket.id);

  socket.on("disconnect", () => {
    console.log("[SOCKET] Client disconnected:", socket.id);
  });
});

setupSocketHandlers(io);

server.listen(PORT, () => {
  console.log(`[OK] Server running on port ${PORT}`);
});
