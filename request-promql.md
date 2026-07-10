# Common Request (HTTP) PromQL Queries

Everyday queries against the **app-level** metrics your Node app exposes via
`prom-client` (demo-2), ordered **ascending by how commonly they're used** — rarer ones
first, the everyday essentials last. `★` = how common (more stars = used more often).

> Metrics in play:
> - `http_requests_total` — counter, labels: `method`, `route`, `status`
> - `http_request_duration_seconds_*` — histogram: `_bucket`, `_sum`, `_count`
>
> Counters (`_total`, `_bucket`, `_count`) only mean something wrapped in `rate(...)`.

---

### 1. Total requests since start — raw counter   ★
```promql
sum(http_requests_total)
```

### 2. Requests in flight / recent volume — count over a window   ★★
```promql
sum(increase(http_requests_total[5m]))
```

### 3. Request rate by route — which endpoints are busy   ★★
```promql
sum by (route) (rate(http_requests_total[1m]))
```

### 4. Average latency — quick and cheap (sum/count)   ★★★
```promql
rate(http_request_duration_seconds_sum[5m])
  / rate(http_request_duration_seconds_count[5m])
```

### 5. Error rate — % of 5xx responses   ★★★★
```promql
100 * sum(rate(http_requests_total{status=~"5.."}[5m]))
        / sum(rate(http_requests_total[5m]))
```

### 6. Request rate (throughput) — total requests/sec   ★★★★
```promql
sum(rate(http_requests_total[1m]))
```

### 7. Latency percentiles — p50 / p90 / p95 / p99   ★★★★★
```promql
histogram_quantile(0.50, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))  # p50
histogram_quantile(0.90, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))  # p90
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))  # p95
histogram_quantile(0.99, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))  # p99
```

---

## The "RED" method (what most dashboards show)

Real-world request dashboards almost always boil down to three signals — **R**ate,
**E**rrors, **D**uration:

| Signal | Query |
|--------|-------|
| **Rate** | `sum(rate(http_requests_total[1m]))` |
| **Errors** | `sum(rate(http_requests_total{status=~"5.."}[1m]))` |
| **Duration** (p95) | `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))` |

---

## Quick reference

| # | Shows | Query gist |
|---|-------|-----------|
| 1 | Total requests | `sum(http_requests_total)` |
| 2 | Volume in window | `sum(increase(...[5m]))` |
| 3 | Rate per route | `sum by (route) (rate(...))` |
| 4 | Avg latency | `rate(_sum)/rate(_count)` |
| 5 | Error % | `5xx rate / total rate` |
| 6 | Throughput | `sum(rate(...[1m]))` |
| 7 | Percentiles | `histogram_quantile(q, sum by (le) (rate(_bucket)))` |

## Notes

- **Always `sum by (le)` before `histogram_quantile`.** You aggregate the *buckets*
  first, then compute the percentile once. Never average percentiles across pods.
- **Break any query down by label** by adding it to `by (...)`, e.g.
  `sum by (route, status) (rate(http_requests_total[1m]))`.
- **`status=~"5.."`** is a regex match for 500–599; use `"4.."` for client errors.
- **Average latency (#4) hides outliers** — it's cheap but a p95/p99 tells you what slow
  users actually feel. Prefer percentiles for SLOs.
- **`increase()` vs `rate()`**: `rate` = per-second, `increase` = total over the window.
  Same data, different units — use `increase` for "how many", `rate` for "how fast".
