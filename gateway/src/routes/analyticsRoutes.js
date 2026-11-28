
const express = require("express");
const { createProxyMiddleware } = require("http-proxy-middleware");

const router = express.Router();

const telemetryServiceUrl =
    process.env.TELEMETRY_SERVICE_URL || "http://127.0.0.1:8001";

// Forward analytics requests to FastAPI.
router.use(
    "/",
    createProxyMiddleware({
        target: telemetryServiceUrl,
        changeOrigin: true,
        logger: console,
        pathRewrite: (path) => {
            return `/api/v1/analytics${path === "/" ? "" : path}`;
        }
    })
);

module.exports = router;
