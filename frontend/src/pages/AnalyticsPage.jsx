import { useEffect, useState } from "react";
import ChartsPanel from "../components/ChartsPanel";
import { exportAnalyticsCsv, fetchAnalytics } from "../services/api";

const AnalyticsPage = () => {
  const [analytics, setAnalytics] = useState({});

  useEffect(() => {
    fetchAnalytics().then(setAnalytics).catch(() => {});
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
