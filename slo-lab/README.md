# SLO & Burn-Rate Monitoring Lab

Prometheus + Grafana + demo app. SLO: **99.9% availability over 30 days**, latency target 95% of requests < 300ms.

## Run

```bash
docker compose up -d --build
```

| Service    | URL                    | Notes                          |
|------------|------------------------|--------------------------------|
| Demo app   | http://localhost:8000  | generates its own traffic      |
| Prometheus | http://localhost:9090  | rules under Status > Rules     |
| Grafana    | http://localhost:3000  | admin / admin, dashboard auto-loaded in folder "SLO" |

Wait ~2 minutes after startup for the first data points.

## Classroom demo (10 min)

1. Open Grafana > SLO folder > "SLO Dashboard". Show: availability ~100%, budget 100%, burn rate ~0.
2. Trigger an incident: open http://localhost:8000/incident/on (error rate jumps to 5%).
3. Within 1-2 min: burn rate panel spikes to ~30-50x (threshold lines at 6x and 14.4x).
4. Prometheus > Alerts: **ErrorBudgetFastBurn** goes pending -> firing (~2 min).
5. Stop it: http://localhost:8000/incident/off. Burn rate decays over the next 5 min (the 5m window drains).
6. Show error budget gauge — it does NOT recover. Budget spent is spent until the 30d window rolls past.

## Files

```
docker-compose.yml           3 services, Prometheus retention set to 180d
app/app.py                   Flask app, synthetic traffic, incident toggle
prometheus/prometheus.yml    scrape config + rule files
prometheus/slo_rules.yml     recording rules: SLIs, 30d SLO, budget, burn rates
prometheus/slo_alerts.yml    multi-window burn-rate alerts (14.4x page, 6x ticket)
grafana/                     auto-provisioned datasource + dashboard
```

## Teaching points baked in

- Recording rules make 30d queries cheap (query the rule, not raw `rate(...[30d])`)
- Multi-window alerts (5m AND 1h) prevent flapping on brief spikes
- Burn rate 14.4x = whole monthly budget gone in ~2 days
- SLO window (30d, where you stand) vs alert windows (5m/1h/6h, how fast it's getting worse)
- In the lab, the budget gauge can go negative fast because the "30d" window only
  contains minutes of data — in production with a full month of history it moves slowly

## Reset everything

```bash
docker compose down -v
```
