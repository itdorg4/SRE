const express = require("express");
const client = require("prom-client");

const app = express();
const PORT = process.env.PORT || 3000;

// --- Prometheus setup ---
const register = new client.Registry();

// Default Node.js process metrics (CPU, memory, event loop, GC, ...)
client.collectDefaultMetrics({ register });

// Custom metric: count HTTP requests by method, route and status
const httpRequestsTotal = new client.Counter({
  name: "http_requests_total",
  help: "Total number of HTTP requests",
  labelNames: ["method", "route", "status"],
  registers: [register],
});

// Custom metric: request duration histogram
const httpRequestDuration = new client.Histogram({
  name: "http_request_duration_seconds",
  help: "Duration of HTTP requests in seconds",
  labelNames: ["method", "route", "status"],
  buckets: [0.005, 0.01, 0.05, 0.1, 0.5, 1, 2, 5],
  registers: [register],
});

// Middleware to record metrics for every request
app.use((req, res, next) => {
  const end = httpRequestDuration.startTimer();
  res.on("finish", () => {
    const route = req.route ? req.route.path : req.path;
    const labels = { method: req.method, route, status: res.statusCode };
    httpRequestsTotal.inc(labels);
    end(labels);
  });
  next();
});

// --- Routes ---
app.get("/", (req, res) => {
  res.send("Hello from the monitored Node.js app! Try /work and /metrics");
});

// Simulate some work with random latency
app.get("/work", async (req, res) => {
  const delay = Math.floor(200 + 800 * (Date.now() % 10) / 10);
  await new Promise((r) => setTimeout(r, delay));
  res.json({ done: true, delayMs: delay });
});

// Metrics endpoint scraped by Prometheus
app.get("/metrics", async (req, res) => {
  res.set("Content-Type", register.contentType);
  res.end(await register.metrics());
});

app.listen(PORT, () => {
  console.log(`App listening on port ${PORT}`);
  console.log(`Metrics available at http://localhost:${PORT}/metrics`);
});
