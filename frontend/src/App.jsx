import { Link, Route, Routes } from "react-router-dom";
import DashboardPage from "./pages/DashboardPage";
import LiveFeedPage from "./pages/LiveFeedPage";
import AnalyticsPage from "./pages/AnalyticsPage";

const App = () => {
  return (
    <div className="layout">
      <aside className="sidebar">
        <h1>Gesture AI</h1>
        <nav>
          <Link to="/">Dashboard</Link>
          <Link to="/live">Live Feed</Link>
          <Link to="/analytics">Analytics</Link>
        </nav>
      </aside>
      <main className="content">
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/live" element={<LiveFeedPage />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
        </Routes>
      </main>
    </div>
  );
};

export default App;
