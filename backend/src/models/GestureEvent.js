const mongoose = require("mongoose");

const gestureEventSchema = new mongoose.Schema(
  {
    gesture: {
      type: String,
      required: true,
      trim: true,
      index: true
    },
    confidence: {
      type: Number,
      required: true,
      min: 0,
      max: 1
    },
    responseTime: {
      type: Number,
      required: true,
      min: 0
    },
    source: {
      type: String,
      default: "ai-module"
    }
  },
  {
    timestamps: true
  }
);

gestureEventSchema.index({ createdAt: -1 });
gestureEventSchema.index({ gesture: 1, createdAt: -1 });

module.exports = mongoose.model("GestureEvent", gestureEventSchema);
