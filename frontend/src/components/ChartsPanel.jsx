import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  LineChart,
  Line,
  CartesianGrid
} from "recharts";

const ChartsPanel = ({ analytics }) => {
  return (
    <div className="grid-2">
      <div className="card chart-card">
        <h3>Gesture Frequency</h3>
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={analytics.gestureFrequency || []}>
            <XAxis dataKey="gesture" stroke="#7a8a9e" />
            <YAxis stroke="#7a8a9e" />
            <Tooltip />
            <Bar dataKey="count" fill="#5c8eff" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="card chart-card">
        <h3>Response Time Graph</h3>
        <ResponsiveContainer width="100%" height={240}>
          <LineChart data={analytics.responseTimeData || []}>
            <CartesianGrid stroke="#1c2435" />
            <XAxis dataKey="createdAt" hide />
            <YAxis stroke="#7a8a9e" />
            <Tooltip />
            <Line type="monotone" dataKey="responseTime" stroke="#00d4a6" dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="card chart-card">
        <h3>Accuracy Graph</h3>
        <ResponsiveContainer width="100%" height={240}>
          <LineChart data={analytics.confidenceData || []}>
            <CartesianGrid stroke="#1c2435" />
            <XAxis dataKey="createdAt" hide />
            <YAxis domain={[0, 1]} stroke="#7a8a9e" />
            <Tooltip />
            <Line type="monotone" dataKey="confidence" stroke="#ffb84d" dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default ChartsPanel;
