# Node Exporter + Prometheus + Grafana Setup

A simple step-by-step guide to monitor a machine using **Node Exporter** (metrics), **Prometheus** (storage/scraping), and **Grafana** (dashboards). Grafana runs on port **3001**.

This guide uses Docker Compose (easiest, no system-wide installs).

---

## Prerequisites

- Docker and Docker Compose installed
- Ports free: `9090` (Prometheus), `9100` (Node Exporter), `3001` (Grafana)

---

## Step 1 — Prometheus config

Create `prometheus.yml`:

```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: "prometheus"
    static_configs:
      - targets: ["localhost:9090"]

  - job_name: "node-exporter"
    static_configs:
      - targets:
          - node-exporter:9100
```

> The target `node-exporter:9100` uses the Docker service name defined below.

---

## Step 2 — Docker Compose file

Create `docker-compose.yml`:

```yaml
services:
  node-exporter:
    image: prom/node-exporter:latest
    container_name: node-exporter
    restart: unless-stopped
    ports:
      - "9100:9100"

  prometheus:
    image: prom/prometheus:latest
    container_name: prometheus
    restart: unless-stopped
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    ports:
      - "9090:9090"

  grafana:
    image: grafana/grafana:latest
    container_name: grafana
    restart: unless-stopped
    ports:
      - "3001:3000"          # host 3001 -> Grafana's internal 3000
    volumes:
      - grafana-data:/var/lib/grafana

volumes:
  grafana-data:
```

---

## Step 3 — Start everything

```bash
docker compose up -d
```

Check that all three containers are running:

```bash
docker compose ps
```

---

## Step 4 — Verify each service

| Service       | URL                         | What to check                    |
|---------------|-----------------------------|----------------------------------|
| Node Exporter | http://localhost:9100/metrics | Raw metrics text                |
| Prometheus    | http://localhost:9090        | Status → Targets = all **UP**    |
| Grafana       | http://localhost:3001        | Login page loads                 |

---

## Step 5 — Log in to Grafana

1. Open **http://localhost:3001**
2. Default login: `admin` / `admin`
3. Set a new password when prompted.

---

## Step 6 — Add Prometheus as a data source

1. Left menu → **Connections → Data sources → Add data source**
2. Choose **Prometheus**
3. Set **URL** to:
   ```
   http://prometheus:9090
   ```
   (use the Docker service name, since Grafana runs in the same network)
4. Click **Save & test** — you should see "Successfully queried".

---

## Step 7 — Import a Node Exporter dashboard

1. Left menu → **Dashboards → New → Import**
2. Enter dashboard ID **1860** (Node Exporter Full)
3. Click **Load**
4. Select your **Prometheus** data source
5. Click **Import**

You now have a full system dashboard (CPU, memory, disk, network).

---

## Common Commands

```bash
docker compose up -d      # start
docker compose ps         # status
docker compose logs -f    # follow logs
docker compose down       # stop and remove containers
docker compose pull       # update images
```

---

## Troubleshooting

- **Target DOWN in Prometheus** → check the container name matches the target (`node-exporter:9100`) and both are on the same compose network.
- **Grafana can't reach Prometheus** → use `http://prometheus:9090`, not `localhost`, inside the data source URL.
- **Port 3001 in use** → change the left side of `"3001:3000"` to another free port.
```
