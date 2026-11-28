
const express = require("express");
const cors = require("cors");
require("dotenv").config();

const telemetryRoutes = require("./routes/telemetryRoutes");
const servicesRoutes = require("./routes/servicesRoutes");
const incidentsRoutes = require("./routes/incidentsRoutes");
const analyticsRoutes = require("./routes/analyticsRoutes");
const requestLogger = require("./middleware/requestLogger");

const app = express();

const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(requestLogger);

// Gateway health check
app.get("/health", (req, res) => {
    res.status(200).json({
        status: "healthy",
        service: "api-gateway",
        timestamp: new Date().toISOString()
    });
});

// API routes
app.use("/api/v1/telemetry", telemetryRoutes);
app.use("/api/v1/services", servicesRoutes);
app.use("/api/v1/incidents", incidentsRoutes);
app.use("/api/v1/analytics", analyticsRoutes);

// Root route
app.get("/", (req, res) => {
    res.status(200).json({
        message: "Welcome to CloudPulse API Gateway",
        status: "running",
        service: "cloudpulse-api-gateway",
        version: "1.0.0"
    });
});

// Start server
app.listen(PORT, () => {
    console.log(`CloudPulse API Gateway running on port ${PORT}`);
});
