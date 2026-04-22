const StatCard = ({ title, value }) => (
  <div className="card">
    <p className="muted">{title}</p>
    <h2>{value}</h2>
  </div>
);

export default StatCard;
