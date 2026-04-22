const express = require("express");
const cors = require("cors");
const gestureRoutes = require("./routes/gestureRoutes");

const createApp = (corsOrigin) => {
  const app = express();

  app.use(cors({ origin: corsOrigin || "*" }));
  app.use(express.json());

  app.get("/health", (req, res) => res.json({ status: "ok" }));
  app.use("/", gestureRoutes);

  app.use((err, req, res, next) => {
    res.status(500).json({ message: err.message || "Internal server error" });
  });

  return app;
};

module.exports = createApp;
