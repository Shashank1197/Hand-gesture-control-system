const { Server } = require("socket.io");

const initializeSocket = (httpServer, corsOrigin) => {
  const io = new Server(httpServer, {
    cors: {
      origin: corsOrigin,
      methods: ["GET", "POST"]
    }
  });

  io.on("connection", (socket) => {
    socket.emit("system:status", { status: "connected", at: new Date().toISOString() });
    socket.on("disconnect", () => {});
  });

  return io;
};

module.exports = initializeSocket;
