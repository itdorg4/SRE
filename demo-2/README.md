# Demo 2 — Monitored Node.js App

A simple Node.js (Express) app instrumented with Prometheus metrics, monitored by
**Prometheus** and **Grafana**.

Unlike demo-1 (which used `node-exporter` for machine metrics), here the **app itself
exposes `/metrics`** using the [`prom-client`](https://github.com/siimon/prom-client)
library — this is how you monitor an application's own behaviour (request rate,
latency, memory, event loop, GC, ...).

## Ports

| Service    | URL                        | Notes                              |
|------------|----------------------------|------------------------------------|
| Node app   | http://localhost:8080      | `/`, `/work`, `/metrics`           |
| Prometheus | http://localhost:9091      | 9091 to avoid clashing with demo-1 |
| Grafana    | http://localhost:3001      | admin / admin                      |

## Files

- `app.js` — Express app exposing `/metrics`
- `package.json` — dependencies (`express`, `prom-client`)
- `Dockerfile` — builds the app image
- `prometheus.yml` — scrapes the app at `app:3000`
- `docker-compose.yml` — app + Prometheus + Grafana

---

## Step 1 — Start the stack

```bash
cd demo-2
docker compose up -d --build
docker compose ps
```

## Step 2 — Generate some traffic

```bash
curl http://localhost:8080/
curl http://localhost:8080/work
# raw metrics the app exposes:
curl http://localhost:8080/metrics
```

## Step 3 — Check Prometheus

1. Open http://localhost:9091 → **Status → Targets**
2. Both `prometheus` and `node-app` should be **UP**.
3. Try a query, e.g. `http_requests_total` or `rate(http_requests_total[1m])`.

## Step 4 — Grafana

1. Open http://localhost:3001 (admin / admin)
2. **Connections → Data sources → Add data source → Prometheus**
3. URL: `http://prometheus:9090`  → **Save & test**
4. **Dashboards → New → Import**, use ID **11159** (Node.js Application Dashboard)
   and select the Prometheus data source.

## Useful queries

```promql
rate(http_requests_total[1m])                                  # request rate
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))  # p95 latency
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))  
process_resident_memory_bytes                                  # memory
nodejs_eventloop_lag_seconds                                   # event loop lag
```

## Alerting to Email (Alertmanager)

Prometheus only **detects** problems (evaluates rules); it hands firing alerts to
**Alertmanager**, which handles grouping, de-duplication, and **sending email**.

```
app metrics ──> Prometheus (alert.rules.yml) ──> Alertmanager (alertmanager.yml) ──> Email
```

### Files added for alerting
- `alert.rules.yml` — 3 rules: `AppDown`, `HighErrorRate` (>5% 5xx), `HighLatencyP95` (p95 > 1s)
- `alertmanager.yml` — SMTP/email settings and routing
- `prometheus.yml` — now has `rule_files:` + an `alerting:` block pointing at `alertmanager:9093`
- `docker-compose.yml` — added the `alertmanager` service (UI on **http://localhost:9093**)

### Step 1 — Create a Gmail App Password
Gmail rejects your normal login password over SMTP. You need a 16-char **App Password**:
1. Enable **2-Step Verification** on the Google account.
2. Go to **Google Account → Security → App passwords**.
3. Generate one (e.g. name it "alertmanager"), copy the 16 characters.

> Not on Gmail? Any SMTP server works — just change `smtp_smarthost`, `smtp_from`,
> and the auth fields in `alertmanager.yml`.

### Step 2 — Put the password in `alertmanager.yml`
```yaml
global:
  smtp_smarthost: "smtp.gmail.com:587"
  smtp_from: "you@gmail.com"
  smtp_auth_username: "you@gmail.com"
  smtp_auth_password: "abcd efgh ijkl mnop"   # <-- the App Password (spaces ok)
```
Set the recipient under `receivers → email_configs → to:`.

### Step 3 — Reload
```bash
docker compose up -d
docker compose restart alertmanager    # pick up alertmanager.yml changes
```

### Step 4 — Verify the wiring
- Prometheus knows about Alertmanager: http://localhost:9091 → **Status → Runtime & Build → Alertmanagers** (or **Status → Targets**).
- Rules are loaded: http://localhost:9091/alerts (all `inactive` = healthy).
- Alertmanager UI: http://localhost:9093.

### Step 5 — Trigger a real alert (easiest: take the app down)
```bash
docker compose stop app          # AppDown fires after 1 minute
# ...wait ~90s, you should get an email...
docker compose start app         # recovers; if send_resolved, you get a "resolved" email
```

Or push a synthetic alert straight through Alertmanager (tests only the email path):
```bash
curl -XPOST http://localhost:9093/api/v2/alerts -H 'Content-Type: application/json' \
  -d '[{"labels":{"alertname":"TestEmail","severity":"warning"},"annotations":{"summary":"hello from alertmanager"}}]'
```

### Troubleshooting email
Watch Alertmanager's logs — the reason is always there:
```bash
docker logs -f demo2-alertmanager | grep -i notify
```
- `535 ... BadCredentials` → wrong/placeholder password, or you used your login
  password instead of an **App Password**.
- No log line at all → the rule isn't firing yet (check `for:` duration) or Prometheus
  isn't pointed at Alertmanager.

## Teardown

```bash
docker compose down          # keep Grafana data
docker compose down -v       # also remove the grafana-data volume
```
