const express = require("express");
const {
  createGestureEvent,
  fetchAnalytics,
  fetchStats,
  fetchRecentEvents,
  exportCsv
} = require("../controllers/gestureController");

const router = express.Router();

router.post("/gesture", createGestureEvent);
router.get("/analytics", fetchAnalytics);
router.get("/stats", fetchStats);
router.get("/events", fetchRecentEvents);
router.get("/analytics/export/csv", exportCsv);

module.exports = router;
