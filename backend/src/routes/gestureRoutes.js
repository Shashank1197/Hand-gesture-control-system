const express = require("express");
const {
  createGestureEvent,
  fetchAnalytics,
  fetchStats,
  exportCsv
} = require("../controllers/gestureController");

const router = express.Router();

router.post("/gesture", createGestureEvent);
router.get("/analytics", fetchAnalytics);
router.get("/stats", fetchStats);
router.get("/analytics/export/csv", exportCsv);

module.exports = router;
