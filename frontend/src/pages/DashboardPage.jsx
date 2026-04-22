import { useEffect, useState } from "react";
import { fetchStats } from "../services/api";
import useLiveGestures from "../hooks/useLiveGestures";
import StatCard from "../components/StatCard";

const DashboardPage = () => {
  const [stats, setStats] = useState(null);
  const { activeGesture, liveCount, systemStatus } = useLiveGestures();

  useEffect(() => {
    fetchStats().then(setStats).catch(() => {});
  }, []);

  return (
    <section>
      <h2>Real-Time Dashboard</h2>
      <div className="grid-3">
        <StatCard title="System Status" value={systemStatus} />
        <StatCard title="Active Gesture" value={activeGesture} />
        <StatCard title="Live Gesture Count" value={liveCount} />
      </div>
      <div className="grid-3">
        <StatCard title="Most Used Gesture" value={stats?.mostUsedGesture || "-"} />
        <StatCard title="Accuracy %" value={stats?.accuracyPercentage || 0} />
        <StatCard title="Avg Response (ms)" value={stats?.avgResponseTime || 0} />
      </div>
    </section>
  );
};

export default DashboardPage;
