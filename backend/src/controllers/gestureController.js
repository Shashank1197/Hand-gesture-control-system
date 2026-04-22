const GestureEvent = require("../models/GestureEvent");
const { getAnalytics, getStats } = require("../services/analyticsService");

const createGestureEvent = async (req, res, next) => {
  try {
    const { gesture, confidence, responseTime, timestamp } = req.body;
    if (
      typeof gesture !== "string" ||
      typeof confidence !== "number" ||
      typeof responseTime !== "number"
    ) {
      return res.status(400).json({ message: "gesture, confidence and responseTime are required" });
    }

    const event = await GestureEvent.create({
      gesture,
      confidence,
      responseTime,
      createdAt: timestamp || undefined
    });

    const io = req.app.get("io");
    if (io) {
      io.emit("gesture:new", {
        id: event._id,
        gesture: event.gesture,
        confidence: event.confidence,
        responseTime: event.responseTime,
        timestamp: event.createdAt
      });
    }

    res.status(201).json(event);
  } catch (error) {
    next(error);
  }
};

const fetchAnalytics = async (req, res, next) => {
  try {
    const data = await getAnalytics();
    res.json(data);
  } catch (error) {
    next(error);
  }
};

const fetchStats = async (req, res, next) => {
  try {
    const data = await getStats();
    res.json(data);
  } catch (error) {
    next(error);
  }
};

const fetchRecentEvents = async (req, res, next) => {
  try {
    const limitParam = Number(req.query.limit);
    const limit = Number.isFinite(limitParam) ? Math.max(1, Math.min(limitParam, 200)) : 50;
    const events = await GestureEvent.find({}, { gesture: 1, confidence: 1, responseTime: 1, createdAt: 1 })
      .sort({ createdAt: -1 })
      .limit(limit)
      .lean();

    res.json(
      events.map((event) => ({
        id: event._id,
        gesture: event.gesture,
        confidence: event.confidence,
        responseTime: event.responseTime,
        timestamp: event.createdAt
      }))
    );
  } catch (error) {
    next(error);
  }
};

const exportCsv = async (req, res, next) => {
  try {
    const events = await GestureEvent.find().sort({ createdAt: -1 }).limit(1000).lean();
    const header = "timestamp,gesture,confidence,responseTime";
    const rows = events.map(
      (e) => `${new Date(e.createdAt).toISOString()},${e.gesture},${e.confidence},${e.responseTime}`
    );
    res.setHeader("Content-Type", "text/csv");
    res.setHeader("Content-Disposition", "attachment; filename=gesture_analytics.csv");
    res.send([header, ...rows].join("\n"));
  } catch (error) {
    next(error);
  }
};

module.exports = {
  createGestureEvent,
  fetchAnalytics,
  fetchStats,
  fetchRecentEvents,
  exportCsv
};
