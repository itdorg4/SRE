# SRE Lab — Prometheus & Grafana

A self-contained monitoring lab you can stand up with one command. It demonstrates
the full observability loop: an instrumented app emits metrics → Prometheus scrapes
and evaluates alert rules → Alertmanager handles alerts → Grafana visualizes everything.

## Stack

| Service        | Port  | What it does                                              |
|----------------|-------|----------------------------------------------------------|
| Grafana        | 3000  | Dashboards (login `admin` / `admin`)                     |
| Prometheus     | 9090  | Scrapes targets, evaluates alert rules                   |
| Alertmanager   | 9093  | Receives and groups alerts                               |
| Node Exporter  | 9100  | Host CPU / memory / disk / network metrics              |
| cAdvisor       | 8080  | Per-container CPU / memory metrics                       |
| demo-app       | 8000  | Flask app with custom RED metrics (rate/errors/duration)|
| loadgen        | —     | Continuously drives traffic at the demo app             |

## Quick start

```bash
cd /Users/itd/Projects/SRE-LAB
docker compose up -d --build
```

Wait ~30s for everything to start and for the load generator to produce data, then open:

- **Grafana**:      http://localhost:3000  (admin / admin)
- **Prometheus**:   http://localhost:9090
- **Alertmanager**: http://localhost:9093

Two dashboards are auto-provisioned under the **SRE Lab** folder in Grafana:
- **Demo App (RED metrics)** — request rate, error ratio, latency percentiles
- **Host & Containers** — host CPU/memory and per-container resource usage

## Demo script (suggested walkthrough)

1. **Prometheus targets** — open http://localhost:9090/targets and show all jobs `UP`.
2. **Run a query** — in Prometheus, run `rate(http_requests_total[1m])` and switch to Graph.
3. **Grafana dashboards** — open the *Demo App* dashboard; watch live request rate and p95 latency.
4. **Trigger an alert** — drive errors/latency harder and watch the alert fire:
   ```bash
   # hammer the error endpoint
   for i in $(seq 1 500); do curl -s localhost:8000/error >/dev/null & done

   # hammer the slow endpoint
   for i in $(seq 1 50); do curl -s localhost:8000/slow >/dev/null & done
   ```
   Watch http://localhost:9090/alerts go from green → pending → firing, then see it
   in Alertmanager at http://localhost:9093.
5. **Kill a target** — `docker compose stop demo-app` and watch the `InstanceDown` alert fire,
   then `docker compose start demo-app` to recover.

## Endpoints on the demo app

- `GET /work`  — fast, healthy responses
- `GET /slow`  — deliberately slow (drives p95 latency)
- `GET /error` — ~30% return HTTP 500 (drives error-rate alert)
- `GET /metrics` — Prometheus exposition format

## Alert rules (prometheus/alert.rules.yml)

- `InstanceDown` — any scrape target down for 1m (critical)
- `HighRequestErrorRate` — demo-app 5xx ratio > 5% for 2m
- `HighRequestLatency` — demo-app p95 latency > 500ms for 2m
- `HighNodeCPU` — host CPU > 85% for 5m

## Useful commands

```bash
docker compose ps                 # status
docker compose logs -f prometheus # follow logs
docker compose restart prometheus # reload after editing prometheus.yml
docker compose down               # stop (keeps data volumes)
docker compose down -v            # stop and wipe Prometheus/Grafana data
```

> Note: On Docker Desktop for Mac, Node Exporter and cAdvisor report metrics from
> the Docker **VM**, not macOS directly — which is exactly what you want for a
> container-monitoring demo.
