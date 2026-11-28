
import { useEffect, useState } from "react";
import "./App.css";

import {
  getServices,
  getTelemetry,
  getIncidents,
  getAnalyticsStatus,
} from "./services/api";

function App() {
  const [services, setServices] = useState([]);
  const [telemetry, setTelemetry] = useState([]);
  const [incidents, setIncidents] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        setLoading(true);
        setError("");

        const [
          servicesData,
          telemetryData,
          incidentsData,
          analyticsData,
        ] = await Promise.all([
          getServices(),
          getTelemetry(),
          getIncidents(),
          getAnalyticsStatus(),
        ]);

        setServices(
          Array.isArray(servicesData)
            ? servicesData
            : servicesData.services || []
        );

        setTelemetry(
          Array.isArray(telemetryData)
            ? telemetryData
            : telemetryData.records || []
        );

        setIncidents(
          Array.isArray(incidentsData)
            ? incidentsData
            : incidentsData.incidents || []
        );

        setAnalytics(analyticsData);
      } catch (err) {
        console.error("Dashboard API error:", err);
        setError(
          err.response?.data?.detail ||
          err.message ||
          "Unable to load dashboard data."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  const openIncidents = incidents.filter(
    (incident) =>
      incident.status === "open" ||
      incident.status === "investigating"
  ).length;

  const latestTelemetry = (serviceName) =>
    telemetry.find((record) => record.service_name === serviceName);

  const getServiceStatus = (serviceName) => {
    const record = latestTelemetry(serviceName);
    return record?.status || "unknown";
  };

  const formatStatus = (status) => {
    if (status === "healthy") return "Healthy";
    if (status === "degraded") return "Degraded";
    if (status === "critical") return "Critical";
    return "Unknown";
  };

  return (
    <div className="dashboard">
      <aside className="sidebar">
        <h2 className="logo">CloudPulse</h2>

        <nav>
          <a className="active" href="#overview">Overview</a>
          <a href="#services">Services</a>
          <a href="#telemetry">Telemetry</a>
          <a href="#incidents">Incidents</a>
          <a href="#analytics">ML Analytics</a>
        </nav>

        <div className="sidebar-footer">
          CloudPulse Monitoring Platform
          <br />
          Version 1.0.0
        </div>
      </aside>

      <main className="main-content" id="overview">
        <header className="topbar">
          <div>
            <h1>Monitoring Overview</h1>
            <p>Monitor your microservices and infrastructure health.</p>
          </div>

          <span className="system-status">
            <span className="status-dot"></span>
            System Monitoring
          </span>
        </header>

        <section className="welcome">
          <h2>Welcome to CloudPulse</h2>
          <p>
            Intelligent cloud monitoring and incident detection
            in one place.
          </p>
        </section>

        {loading && (
          <div className="content-card">
            Loading monitoring data...
          </div>
        )}

        {error && (
          <div className="content-card error-message">
            <h2>Unable to load dashboard data</h2>
            <p>{error}</p>
            <p>Check that both FastAPI and the API Gateway are running.</p>
          </div>
        )}

        {!loading && !error && (
          <>
            <section className="metrics-grid">
              <div className="metric-card">
                <p>Total Services</p>
                <h2>{services.length}</h2>
                <span>Registered services</span>
              </div>

              <div className="metric-card">
                <p>Open Incidents</p>
                <h2>{openIncidents}</h2>
                <span>Require attention</span>
              </div>

              <div className="metric-card">
                <p>ML Model</p>
                <h2 className={analytics?.is_trained ? "healthy-text" : ""}>
                  {analytics?.is_trained ? "Trained" : "Not Trained"}
                </h2>
                <span>{analytics?.algorithm || "No model information"}</span>
              </div>

              <div className="metric-card">
                <p>API Gateway</p>
                <h2 className="healthy-text">Online</h2>
                <span>Port 3000</span>
              </div>
            </section>

            <section className="content-card" id="services">
              <h2>Monitored Services</h2>
              <p>Live service information from the backend.</p>

              {services.map((service) => {
                const status = getServiceStatus(service.service_name);

                return (
                  <div className="service-row" key={service.id}>
                    <span>{service.service_name}</span>
                    <span className={`status ${status}`}>
                      {formatStatus(status)}
                    </span>
                  </div>
                );
              })}

              {services.length === 0 && (
                <p>No registered services found.</p>
              )}
            </section>

            <section className="content-card" id="telemetry">
              <h2>Latest Telemetry</h2>
              <p>Recent monitoring measurements received by CloudPulse.</p>

              <div className="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>Service</th>
                      <th>CPU</th>
                      <th>Memory</th>
                      <th>Latency</th>
                      <th>Error Rate</th>
                      <th>Status</th>
                    </tr>
                  </thead>

                  <tbody>
                    {telemetry.slice(0, 10).map((record, index) => (
                      <tr key={record.id || record.timestamp || index}>
                        <td>{record.service_name}</td>
                        <td>{record.cpu_usage_percent}%</td>
                        <td>{record.memory_usage_percent}%</td>
                        <td>{record.response_latency_ms} ms</td>
                        <td>{record.error_rate_percent}%</td>
                        <td>
                          <span className={`status ${record.status}`}>
                            {formatStatus(record.status)}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {telemetry.length === 0 && (
                <p>No telemetry records found.</p>
              )}
            </section>

            <section className="content-card" id="incidents">
              <h2>Recent Incidents</h2>
              <p>Incidents detected by CloudPulse.</p>

              <div className="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>Service</th>
                      <th>Incident</th>
                      <th>Severity</th>
                      <th>Status</th>
                    </tr>
                  </thead>

                  <tbody>
                    {incidents.slice(0, 10).map((incident) => (
                      <tr key={incident.id}>
                        <td>{incident.service_name}</td>
                        <td>{incident.incident_type}</td>
                        <td>{incident.severity}</td>
                        <td>{incident.status}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {incidents.length === 0 && (
                <p>No incidents found.</p>
              )}
            </section>

            <section className="content-card" id="analytics">
              <h2>ML Anomaly Detection</h2>
              <p>
                Algorithm: {analytics?.algorithm || "Not available"}
              </p>
              <p>
                Model trained: {analytics?.is_trained ? "Yes" : "No"}
              </p>
              <p>
                Baseline records: {analytics?.baseline_record_count ?? 0}
              </p>
            </section>
          </>
        )}

        <footer>
          CloudPulse © 2026 | Cloud Monitoring Platform
        </footer>
      </main>
    </div>
  );
}

export default App;
