import random
import time

from flask import Flask, Response, request
from prometheus_client import (
    Counter,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST,
)

app = Flask(__name__)

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["endpoint"],
    buckets=(0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)


@app.route("/")
def index():
    return "SRE Lab demo app. Try /work, /slow, /error, /metrics\n"


@app.route("/work")
def work():
    start = time.time()
    # Normal endpoint: fast, occasional small jitter.
    time.sleep(random.uniform(0.01, 0.08))
    status = "200"
    REQUEST_LATENCY.labels("/work").observe(time.time() - start)
    REQUEST_COUNT.labels(request.method, "/work", status).inc()
    return "ok\n"


@app.route("/slow")
def slow():
    start = time.time()
    # Deliberately slow to drive up p95 latency for the latency alert.
    time.sleep(random.uniform(0.3, 1.2))
    REQUEST_LATENCY.labels("/slow").observe(time.time() - start)
    REQUEST_COUNT.labels(request.method, "/slow", "200").inc()
    return "slow ok\n"


@app.route("/error")
def error():
    start = time.time()
    # ~30% of calls return 500 to drive the error-rate alert.
    status = "500" if random.random() < 0.3 else "200"
    time.sleep(random.uniform(0.01, 0.05))
    REQUEST_LATENCY.labels("/error").observe(time.time() - start)
    REQUEST_COUNT.labels(request.method, "/error", status).inc()
    return ("boom\n", 500) if status == "500" else ("ok\n", 200)


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
