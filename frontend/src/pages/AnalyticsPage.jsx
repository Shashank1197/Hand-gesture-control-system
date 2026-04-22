import { useEffect, useState } from "react";
import ChartsPanel from "../components/ChartsPanel";
import { exportAnalyticsCsv, fetchAnalytics } from "../services/api";
import { socket } from "../services/socket";

const AnalyticsPage = () => {
  const [analytics, setAnalytics] = useState({});

  useEffect(() => {
    fetchAnalytics().then(setAnalytics).catch(() => {});
  }, []);

  useEffect(() => {
    let timeoutId;
    const refreshAnalytics = () => {
      if (timeoutId) {
        clearTimeout(timeoutId);
      }
      timeoutId = setTimeout(() => {
        fetchAnalytics().then(setAnalytics).catch(() => {});
      }, 200);
    };

    socket.on("gesture:new", refreshAnalytics);
    return () => {
      if (timeoutId) {
        clearTimeout(timeoutId);
      }
      socket.off("gesture:new", refreshAnalytics);
    };
  }, []);

  return (
    <section>
      <div className="row-between">
        <h2>Analytics</h2>
        <a className="button" href={exportAnalyticsCsv()}>
          Export CSV
        </a>
      </div>
      <ChartsPanel analytics={analytics} />
    </section>
  );
};

export default AnalyticsPage;
