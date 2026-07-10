"""
SLO Demo App - simulates a web service with built-in traffic.

Exposes:
  /metrics       Prometheus metrics
  /              status page
  /incident/on   start an incident (error rate jumps to ~5%, latency degrades)
  /incident/off  end the incident (back to ~0.02% errors)

Normal mode burns the 99.9% error budget very slowly.
Incident mode burns it ~50x faster than budget -> fast-burn alert fires.
"""
import random
import threading
import time

from flask import Flask
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

REQUESTS = Counter(
    "http_requests_total", "Total HTTP requests", ["code"]
)
LATENCY = Histogram(
    "http_request_duration_seconds",
    "Request duration in seconds",
    buckets=[0.05, 0.1, 0.2, 0.3, 0.5, 1.0, 2.0],
)
INCIDENT = Gauge("app_incident_active", "1 if incident mode is on")

state = {"incident": False}


def traffic_generator():
    """Simulate ~50 requests/sec forever."""
    while True:
        incident = state["incident"]
        # error probability: 0.02% normally, 5% during incident
        err_p = 0.05 if incident else 0.0002
        for _ in range(5):
            is_error = random.random() < err_p
            code = "500" if is_error else "200"
            REQUESTS.labels(code=code).inc()
            # latency: mostly fast, tail gets worse during incident
            if incident and random.random() < 0.3:
                latency = random.uniform(0.5, 2.0)
            else:
                latency = random.expovariate(1 / 0.08)  # ~80ms avg
            LATENCY.observe(min(latency, 2.5))
        time.sleep(0.1)


@app.route("/")
def index():
    mode = "INCIDENT ACTIVE" if state["incident"] else "healthy"
    return (
        f"<h1>SLO Demo App</h1><p>Status: <b>{mode}</b></p>"
        "<p><a href='/incident/on'>Start incident</a> | "
        "<a href='/incident/off'>Stop incident</a> | "
        "<a href='/metrics'>Metrics</a></p>"
    )


@app.route("/incident/on")
def incident_on():
    state["incident"] = True
    INCIDENT.set(1)
    return "Incident started. Error rate ~5%. Watch the burn rate in Grafana."


@app.route("/incident/off")
def incident_off():
    state["incident"] = False
    INCIDENT.set(0)
    return "Incident resolved. Error rate back to normal."


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    t = threading.Thread(target=traffic_generator, daemon=True)
    t.start()
    app.run(host="0.0.0.0", port=8000)
