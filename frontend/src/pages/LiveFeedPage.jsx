import useLiveGestures from "../hooks/useLiveGestures";

const LiveFeedPage = () => {
  const { latestEvents } = useLiveGestures();

  return (
    <section>
      <h2>Live Feed</h2>
      <div className="card">
        <table className="table">
          <thead>
            <tr>
              <th>Timestamp</th>
              <th>Gesture</th>
              <th>Confidence</th>
              <th>Response Time</th>
            </tr>
          </thead>
          <tbody>
            {latestEvents.map((event) => (
              <tr key={event.id}>
                <td>{new Date(event.timestamp).toLocaleTimeString()}</td>
                <td>{event.gesture}</td>
                <td>{event.confidence}</td>
                <td>{event.responseTime} ms</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
};

export default LiveFeedPage;
