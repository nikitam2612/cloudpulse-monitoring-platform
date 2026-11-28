
import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:3000/api/v1",
  timeout: 10000,
});

// Fetch registered microservices
export const getServices = async () => {
  const response = await api.get("/services");
  return response.data;
};

// Fetch telemetry records
export const getTelemetry = async () => {
  const response = await api.get("/telemetry");
  return response.data;
};

// Fetch incidents
export const getIncidents = async () => {
  const response = await api.get("/incidents");
  return response.data;
};

// Fetch ML model status
export const getAnalyticsStatus = async () => {
  const response = await api.get("/analytics/status");
  return response.data;
};

export default api;
