# E-commerce Application Monitoring with Prometheus and Grafana

This project demonstrates a complete monitoring solution for an e-commerce application using **Prometheus** for metrics collection and **Grafana** for visualization. The setup includes a Python Flask application that exposes various business and technical metrics.

## 📋 Table of Contents

- [Architecture Overview](#architecture-overview)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Step-by-Step Setup Instructions](#step-by-step-setup-instructions)
- [Accessing the Services](#accessing-the-services)
- [Understanding the Metrics](#understanding-the-metrics)
- [Grafana Dashboard](#grafana-dashboard)
- [Load Testing](#load-testing)
- [Alerting](#alerting)
- [Troubleshooting](#troubleshooting)
- [Project Structure](#project-structure)

## 🏗️ Architecture Overview

The monitoring stack consists of:

1. **E-commerce Application** (Flask) - Exposes business metrics
2. **Prometheus** - Collects and stores metrics
3. **Grafana** - Visualizes metrics through dashboards
4. **Node Exporter** - System-level metrics (CPU, memory, disk)
5. **cAdvisor** - Container metrics

```
┌─────────────────┐
│   Grafana       │◄─── Queries metrics
│   (Port 3000)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Prometheus    │◄─── Scrapes metrics
│   (Port 9090)   │
└────────┬────────┘
         │
    ┌────┴─────┬──────────┬────────────┐
    ▼          ▼          ▼            ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
│E-comm  │ │Node    │ │cAdvisor│ │Alerts  │
│App     │ │Exporter│ │        │ │        │
│:5001   │ │:9100   │ │:8080   │ │        │
└────────┘ └────────┘ └────────┘ └────────┘
```

## ✨ Features

### Application Metrics
- **Request Rate**: Total requests per second by endpoint
- **Request Latency**: P50 and P95 latency measurements
- **Active Users**: Current number of active users
- **Order Tracking**: Success/failure rates for orders
- **Product Views**: Track most viewed products
- **Inventory Levels**: Real-time stock monitoring
- **Cart Metrics**: Shopping cart size distribution
- **Error Rate**: HTTP error tracking

### Monitoring Features
- Pre-configured Grafana dashboard
- Prometheus alerting rules
- System metrics (CPU, memory, disk)
- Container metrics (cAdvisor)
- Auto-provisioned datasources
- Health checks for all services

## 🔧 Prerequisites

Before starting, ensure you have the following installed:

- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 2.0 or higher
- **Python 3.11+** (for local development/testing)
- **curl** or **wget** (for testing endpoints)

### Verify Prerequisites

```bash
# Check Docker
docker --version

# Check Docker Compose
docker compose version

# Check Python (optional)
python3 --version
```

## 🚀 Quick Start

Get the entire stack up and running in 3 commands:

```bash
# 1. Clone or navigate to the project directory
cd /path/to/SRE

# 2. Build and start all services
docker compose up -d

# 3. Wait for services to be ready (30-60 seconds)
docker compose ps
```

That's it! Now jump to [Accessing the Services](#accessing-the-services).

## 📖 Step-by-Step Setup Instructions

### Step 1: Verify Project Structure

Ensure your project has the following structure:

```
SRE/
├── app.py                          # E-commerce Flask application
├── requirements.txt                # Python dependencies
├── Dockerfile                      # Application container definition
├── docker-compose.yml              # Multi-container orchestration
├── prometheus.yml                  # Prometheus configuration
├── alerts.yml                      # Prometheus alert rules
├── load_generator.py               # Load testing script
├── grafana/
│   ├── provisioning/
│   │   ├── datasources/
│   │   │   └── prometheus.yml     # Grafana datasource config
│   │   └── dashboards/
│   │       └── dashboard.yml      # Dashboard provisioning
│   └── dashboards/
│       └── ecommerce-dashboard.json # Pre-built dashboard
└── README.md                       # This file
```

### Step 2: Build the Docker Images

```bash
# Build the application image
docker compose build

# Verify the image was created
docker images | grep ecommerce
```

### Step 3: Start the Services

```bash
# Start all services in detached mode
docker compose up -d

# View logs for all services
docker compose logs -f

# View logs for a specific service
docker compose logs -f ecommerce-app
```

### Step 4: Verify All Services Are Running

```bash
# Check status of all containers
docker compose ps

# All services should show "Up" or "healthy" status
# Expected output:
# NAME              IMAGE                           STATUS
# ecommerce-app     sre-ecommerce-app              Up (healthy)
# prometheus        prom/prometheus:latest         Up
# grafana           grafana/grafana:latest         Up
# node-exporter     prom/node-exporter:latest      Up
# cadvisor          gcr.io/cadvisor/cadvisor       Up
```

### Step 5: Test the E-commerce Application

```bash
# Test the home endpoint
curl http://localhost:5001/

# Get products
curl http://localhost:5001/products

# View a specific product
curl http://localhost:5001/products/1

# Create an order (POST request)
curl -X POST http://localhost:5001/orders

# Check metrics endpoint
curl http://localhost:5001/metrics
```

### Step 6: Access Prometheus

1. Open your browser and navigate to: **http://localhost:9090**
2. Click on "Status" → "Targets" to verify all targets are UP
3. Try some queries in the query box:
   - `rate(ecommerce_requests_total[5m])` - Request rate
   - `ecommerce_active_users` - Active users
   - `up` - Service availability

### Step 7: Access Grafana

1. Open your browser and navigate to: **http://localhost:3000**
2. Login with default credentials:
   - **Username**: `admin`
   - **Password**: `admin`
   - (You'll be prompted to change the password)
3. Navigate to "Dashboards" → "E-commerce Application Dashboard"
4. The dashboard should display metrics from your application

### Step 8: Generate Load (Optional)

To see more interesting metrics, generate some traffic:

```bash
# Install Python dependencies locally
pip install requests

# Run the load generator (runs for 60 minutes by default)
python load_generator.py

# Or run it in the background
nohup python load_generator.py &
```

Alternatively, use a simple curl loop:

```bash
# Generate 100 requests
for i in {1..100}; do
  curl -s http://localhost:5001/products > /dev/null
  curl -s http://localhost:5001/products/$(($RANDOM % 4 + 1)) > /dev/null
  curl -s -X POST http://localhost:5001/orders > /dev/null
  sleep 0.5
done
```

## 🌐 Accessing the Services

| Service | URL | Credentials | Description |
|---------|-----|-------------|-------------|
| **E-commerce App** | http://localhost:5001 | None | Main application |
| **Prometheus** | http://localhost:9090 | None | Metrics database & query interface |
| **Grafana** | http://localhost:3000 | admin/admin | Visualization dashboards |
| **Node Exporter** | http://localhost:9100/metrics | None | System metrics |
| **cAdvisor** | http://localhost:8080 | None | Container metrics |

## 📊 Understanding the Metrics

### Application Metrics

The e-commerce application exposes the following Prometheus metrics:

#### Counter Metrics (always increasing)
- `ecommerce_requests_total{method, endpoint, status}` - Total HTTP requests
- `ecommerce_orders_total{status}` - Total orders (success/failed)
- `ecommerce_product_views_total{product_id}` - Product view count

#### Histogram Metrics (distribution)
- `ecommerce_request_duration_seconds` - Request latency distribution
- `ecommerce_cart_size` - Shopping cart size distribution

#### Gauge Metrics (can go up and down)
- `ecommerce_active_users` - Current active users
- `ecommerce_inventory_level{product_id}` - Current stock levels

### Sample Prometheus Queries

```promql
# Request rate per endpoint (last 5 minutes)
rate(ecommerce_requests_total[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(ecommerce_request_duration_seconds_bucket[5m]))

# Error rate
rate(ecommerce_requests_total{status=~"5.."}[5m]) / rate(ecommerce_requests_total[5m])

# Total successful orders in last hour
increase(ecommerce_orders_total{status="success"}[1h])

# Top 5 viewed products
topk(5, sum by(product_id) (increase(ecommerce_product_views_total[1h])))
```

## 📈 Grafana Dashboard

The pre-configured dashboard includes:

### Panels

1. **Request Rate (per second)** - Time series showing requests by endpoint
2. **Active Users** - Gauge showing current active users
3. **Request Latency (P50, P95)** - Response time percentiles
4. **Orders by Status** - Pie chart of successful vs failed orders
5. **Top 5 Viewed Products** - Bar chart of most popular products
6. **Inventory Levels** - Gauges showing stock levels per product
7. **Error Rate** - Current error percentage
8. **Total Requests** - Request count in last hour
9. **Successful Orders** - Order count in last hour
10. **Service Status** - Health indicator

### Customizing the Dashboard

1. Click the **gear icon** (⚙️) on any panel to edit
2. Modify queries, visualization type, or thresholds
3. Click **Save Dashboard** (💾) to persist changes
4. Export as JSON: **Share** → **Export** → **Save to file**

## 🧪 Load Testing

The included `load_generator.py` simulates realistic user behavior:

### Usage

```bash
# Run with defaults (5 users, 60 minutes)
python load_generator.py

# Edit the script to customize parameters
# At the bottom of load_generator.py:
# run_load_test(duration_minutes=120, users=10)
```

### User Session Flow

The load generator simulates:
1. Viewing product list
2. Viewing a specific product (random 1-4)
3. 50% chance: Add to cart
4. 70% chance (if cart): Create order
5. Random delays between actions

## 🚨 Alerting

Prometheus is configured with alert rules in `alerts.yml`:

### Configured Alerts

| Alert | Condition | Severity | Description |
|-------|-----------|----------|-------------|
| **HighErrorRate** | Error rate > 5% for 5min | Critical | Too many 5xx errors |
| **HighLatency** | P95 > 1s for 5min | Warning | Slow response times |
| **LowInventory** | Stock < 10 items | Warning | Low product inventory |
| **HighOrderFailureRate** | Failed orders > 20% | Critical | Order processing issues |
| **ServiceDown** | Service unavailable for 1min | Critical | Application is down |
| **HighActiveUsers** | Users > 130 for 10min | Info | Consider scaling |

### Viewing Alerts

1. Go to Prometheus: http://localhost:9090/alerts
2. See active alerts and their status
3. Alerts can be integrated with Alertmanager for notifications

### Adding New Alerts

Edit `alerts.yml` and add new rules:

```yaml
- alert: CustomAlert
  expr: your_metric > threshold
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "Alert description"
    description: "Detailed message"
```

Then reload Prometheus:

```bash
# Reload configuration without restart
curl -X POST http://localhost:9090/-/reload
```

## 🔍 Troubleshooting

### Services Won't Start

```bash
# Check logs for errors
docker compose logs

# Check specific service
docker compose logs ecommerce-app

# Verify ports are not in use
lsof -i :5000
lsof -i :9090
lsof -i :3000
```

### No Metrics in Grafana

1. **Check Prometheus targets**: http://localhost:9090/targets
   - All should show "UP" status
   - If DOWN, check service logs

2. **Check Grafana datasource**:
   - Go to Configuration → Data Sources
   - Click "Prometheus"
   - Click "Test" button (should be green)

3. **Verify metrics endpoint**:
   ```bash
   curl http://localhost:5000/metrics
   ```

### Dashboard Shows No Data

1. **Check time range**: Ensure you're looking at recent data (e.g., "Last 1 hour")
2. **Generate traffic**: Run some curl commands or the load generator
3. **Verify queries**: Click "Edit" on a panel and check the query returns data

### Cannot Access Grafana

```bash
# Check if Grafana is running
docker compose ps grafana

# Restart Grafana
docker compose restart grafana

# Check logs
docker compose logs grafana
```

### Prometheus Not Scraping

```bash
# Verify prometheus.yml is mounted correctly
docker compose exec prometheus cat /etc/prometheus/prometheus.yml

# Check Prometheus logs
docker compose logs prometheus

# Reload configuration
docker compose restart prometheus
```

### High Memory Usage

```bash
# Check container stats
docker stats

# Reduce retention period in docker-compose.yml:
# Add to prometheus command:
# - '--storage.tsdb.retention.time=7d'
```

## 📁 Project Structure

```
SRE/
│
├── app.py                              # Flask application with metrics
├── requirements.txt                    # Python dependencies
├── Dockerfile                          # Application container
├── docker-compose.yml                  # Multi-container orchestration
├── prometheus.yml                      # Prometheus scrape configs
├── alerts.yml                          # Alert rules
├── load_generator.py                   # Traffic simulation tool
├── .gitignore                          # Git ignore patterns
│
├── grafana/
│   ├── provisioning/
│   │   ├── datasources/
│   │   │   └── prometheus.yml         # Auto-provision Prometheus datasource
│   │   └── dashboards/
│   │       └── dashboard.yml          # Auto-provision dashboards
│   └── dashboards/
│       └── ecommerce-dashboard.json   # E-commerce dashboard definition
│
└── README.md                           # This documentation
```

## 🛠️ Advanced Configuration

### Scaling the Application

```bash
# Run multiple instances of the e-commerce app
docker compose up -d --scale ecommerce-app=3

# Update prometheus.yml to discover all instances
# Use Docker DNS or service discovery
```

### Persistent Data

Data is persisted in Docker volumes:
- `prometheus_data` - Metrics storage
- `grafana_data` - Dashboards and settings

```bash
# Backup volumes
docker run --rm -v sre_prometheus_data:/data -v $(pwd):/backup alpine tar czf /backup/prometheus_backup.tar.gz /data

# Restore volumes
docker run --rm -v sre_prometheus_data:/data -v $(pwd):/backup alpine tar xzf /backup/prometheus_backup.tar.gz -C /
```

### Custom Metrics

Add new metrics in `app.py`:

```python
from prometheus_client import Counter

MY_METRIC = Counter('my_custom_metric', 'Description', ['label1'])

# Increment the metric
MY_METRIC.labels(label1='value').inc()
```

## 🧹 Cleanup

### Stop All Services

```bash
# Stop services but keep data
docker compose stop

# Start again later
docker compose start
```

### Remove Everything

```bash
# Stop and remove containers, networks
docker compose down

# Remove volumes (deletes all data)
docker compose down -v

# Remove images
docker compose down --rmi all
```

## 📚 Additional Resources

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Prometheus Client Python](https://github.com/prometheus/client_python)
- [PromQL Tutorial](https://prometheus.io/docs/prometheus/latest/querying/basics/)
- [Grafana Dashboards](https://grafana.com/grafana/dashboards/)

## 💡 Tips

1. **Use Labels Wisely**: Labels create new time series, avoid high cardinality
2. **Set Appropriate Scrape Intervals**: Balance freshness vs storage
3. **Configure Retention**: Default is 15 days, adjust based on needs
4. **Use Recording Rules**: Pre-compute complex queries for dashboard performance
5. **Monitor the Monitors**: Check Prometheus and Grafana resource usage

## 🤝 Contributing

Feel free to extend this project:
- Add more application endpoints
- Create additional Grafana dashboards
- Implement more sophisticated alerts
- Add Alertmanager for notification routing
- Integrate with external systems (Slack, PagerDuty, etc.)

## 📝 License

This project is provided as-is for educational and demonstration purposes.

---

**Happy Monitoring! 🎉**

For questions or issues, check the logs first:
```bash
docker compose logs -f
```
