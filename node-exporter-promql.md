# Common Node Exporter PromQL Queries

Simple, everyday queries against `node-exporter` metrics, ordered **ascending by how
commonly they're used** — the rarer/nice-to-have ones first, the everyday essentials
last. `★` = how common (more stars = you'll use it more often).

> Tip: node-exporter metrics are always prefixed `node_`. Counters (ending in
> `_total`) must be wrapped in `rate(...)` before they mean anything.

---

### 1. Uptime — how long since the machine booted   ★
```promql
time() - node_boot_time_seconds
```

### 2. System load (1-minute load average)   ★
```promql
node_load1
```

### 3. Network traffic — receive / transmit bytes per second   ★★
```promql
rate(node_network_receive_bytes_total[5m])      # inbound  (bytes/s)
rate(node_network_transmit_bytes_total[5m])     # outbound (bytes/s)
```

### 4. Disk I/O — read / write bytes per second   ★★
```promql
rate(node_disk_read_bytes_total[5m])
rate(node_disk_written_bytes_total[5m])
```

### 5. Filesystem usage — % of disk used   ★★★
```promql
100 * (1 - node_filesystem_avail_bytes{fstype!~"tmpfs|overlay"}
          / node_filesystem_size_bytes{fstype!~"tmpfs|overlay"})
```

### 6. Available memory — % free   ★★★
```promql
100 * (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)
```

### 7. Memory used — % in use   ★★★★
```promql
100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)
```

### 8. CPU usage — % busy across all cores   ★★★★★
```promql
100 * (1 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])))
```

### 9. Is the target up? — the single most-used check   ★★★★★
```promql
up{job="node-exporter"}
```

---

## Quick reference

| # | Metric shown | Query gist |
|---|--------------|-----------|
| 1 | Uptime | `time() - node_boot_time_seconds` |
| 2 | Load avg | `node_load1` |
| 3 | Network B/s | `rate(node_network_*_bytes_total[5m])` |
| 4 | Disk B/s | `rate(node_disk_*_bytes_total[5m])` |
| 5 | Disk used % | `1 - avail/size` |
| 6 | Mem free % | `MemAvailable/MemTotal` |
| 7 | Mem used % | `1 - MemAvailable/MemTotal` |
| 8 | CPU busy % | `1 - rate(cpu idle)` |
| 9 | Target up | `up{job="node-exporter"}` |

## Notes

- **`[5m]` is the lookback window** for `rate()` — bigger = smoother, slower to react.
  Use `[1m]` for snappier graphs on a busy box.
- **`avg by (instance)`** collapses per-CPU series into one number per host. Drop it to
  see each core separately.
- **`{mode="idle"}`** is the trick behind CPU usage: node-exporter reports idle time, so
  busy % = `100 - idle%`.
- **`fstype!~"tmpfs|overlay"`** filters out virtual filesystems so disk % reflects real
  disks only.
