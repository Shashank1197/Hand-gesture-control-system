require("dotenv").config();
const http = require("http");
const connectDB = require("./config/db");
const createApp = require("./app");
const initializeSocket = require("./sockets/socketManager");
const logger = require("./utils/logger");

const PORT = process.env.PORT || 5000;
const CORS_ORIGIN = process.env.CORS_ORIGIN || "http://localhost:3000";

const startServer = async () => {
  await connectDB();
  const app = createApp(CORS_ORIGIN);
  const server = http.createServer(app);
  const io = initializeSocket(server, CORS_ORIGIN);
  app.set("io", io);

  server.listen(PORT, () => {
    logger.info(`Backend running on port ${PORT}`);
  });
};

startServer().catch((error) => {
  logger.error("Server failed to start:", error);
  process.exit(1);
});
