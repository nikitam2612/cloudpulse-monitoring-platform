
const express = require("express");
const { createProxyMiddleware } = require("http-proxy-middleware");

const router = express.Router();

const telemetryServiceUrl =
    process.env.TELEMETRY_SERVICE_URL || "http://127.0.0.1:8001";

// Forward telemetry API requests to FastAPI.
router.use(
    "/",
    createProxyMiddleware({
        target: telemetryServiceUrl,
        changeOrigin: true,
        logger: console,
        pathRewrite: {
            "^/": "/api/v1/telemetry"
        }
    })
);

module.exports = router;
