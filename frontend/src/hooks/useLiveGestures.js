import { useEffect, useState } from "react";
import { socket } from "../services/socket";
import { fetchRecentEvents } from "../services/api";

const useLiveGestures = () => {
  const [activeGesture, setActiveGesture] = useState("Waiting...");
  const [liveCount, setLiveCount] = useState(0);
  const [latestEvents, setLatestEvents] = useState([]);
  const [systemStatus, setSystemStatus] = useState("disconnected");

  useEffect(() => {
    fetchRecentEvents(50)
      .then((events) => {
        setLatestEvents(events);
        if (events.length > 0) {
          setActiveGesture(events[0].gesture);
          setLiveCount(events.length);
        }
      })
      .catch(() => {});

    socket.on("connect", () => setSystemStatus("connected"));
    socket.on("disconnect", () => setSystemStatus("disconnected"));
    socket.on("system:status", (payload) => setSystemStatus(payload.status));
    socket.on("gesture:new", (event) => {
      setActiveGesture(event.gesture);
      setLiveCount((prev) => prev + 1);
      setLatestEvents((prev) => [event, ...prev].slice(0, 15));
    });

    return () => {
      socket.off("connect");
      socket.off("disconnect");
      socket.off("system:status");
      socket.off("gesture:new");
    };
  }, []);

  return { activeGesture, liveCount, latestEvents, systemStatus };
};

export default useLiveGestures;
