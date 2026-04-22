const GestureEvent = require("../models/GestureEvent");

const getStats = async () => {
  const [totalEvents, avgMetrics, mostUsed] = await Promise.all([
    GestureEvent.countDocuments(),
    GestureEvent.aggregate([
      {
        $group: {
          _id: null,
          avgConfidence: { $avg: "$confidence" },
          avgResponseTime: { $avg: "$responseTime" }
        }
      }
    ]),
    GestureEvent.aggregate([
      { $group: { _id: "$gesture", count: { $sum: 1 } } },
      { $sort: { count: -1 } },
      { $limit: 1 }
    ])
  ]);

  return {
    totalEvents,
    accuracyPercentage: Number(((avgMetrics[0]?.avgConfidence || 0) * 100).toFixed(2)),
    avgResponseTime: Number((avgMetrics[0]?.avgResponseTime || 0).toFixed(2)),
    mostUsedGesture: mostUsed[0]?._id || "N/A"
  };
};

const getAnalytics = async () => {
  const [gestureFrequency, dailyTrend, responseTimeData, confidenceData] = await Promise.all([
    GestureEvent.aggregate([
      { $group: { _id: "$gesture", count: { $sum: 1 } } },
      { $sort: { count: -1 } }
    ]),
    GestureEvent.aggregate([
      {
        $group: {
          _id: { $dateToString: { format: "%Y-%m-%d", date: "$createdAt" } },
          count: { $sum: 1 }
        }
      },
      { $sort: { _id: 1 } }
    ]),
    GestureEvent.find({}, { createdAt: 1, responseTime: 1, _id: 0 }).sort({ createdAt: -1 }).limit(100).lean(),
    GestureEvent.find({}, { createdAt: 1, confidence: 1, _id: 0 }).sort({ createdAt: -1 }).limit(100).lean()
  ]);

  return {
    gestureFrequency: gestureFrequency.map((item) => ({ gesture: item._id, count: item.count })),
    dailyTrend: dailyTrend.map((item) => ({ date: item._id, count: item.count })),
    responseTimeData: responseTimeData.reverse(),
    confidenceData: confidenceData.reverse()
  };
};

module.exports = {
  getStats,
  getAnalytics
};
