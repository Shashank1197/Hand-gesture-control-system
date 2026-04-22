require("dotenv").config();
const connectDB = require("../src/config/db");
const GestureEvent = require("../src/models/GestureEvent");

const gestures = [
  "Pause",
  "Volume Up",
  "Volume Down",
  "Brightness Up",
  "Brightness Down",
  "Cursor Move",
  "Click"
];

const seed = async () => {
  await connectDB();
  await GestureEvent.deleteMany({});

  const docs = Array.from({ length: 80 }, (_, i) => {
    const confidence = Number((0.65 + Math.random() * 0.34).toFixed(2));
    return {
      gesture: gestures[i % gestures.length],
      confidence,
      responseTime: Math.floor(30 + Math.random() * 110),
      createdAt: new Date(Date.now() - (80 - i) * 3600 * 1000)
    };
  });

  await GestureEvent.insertMany(docs);
  console.log("Seed data inserted");
  process.exit(0);
};

seed().catch((error) => {
  console.error(error);
  process.exit(1);
});
