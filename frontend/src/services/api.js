import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:5000";

const api = axios.create({
  baseURL: API_BASE
});

export const fetchStats = async () => (await api.get("/stats")).data;
export const fetchAnalytics = async () => (await api.get("/analytics")).data;
export const fetchRecentEvents = async (limit = 50) => (await api.get(`/events?limit=${limit}`)).data;
export const exportAnalyticsCsv = () => `${API_BASE}/analytics/export/csv`;

export default api;
