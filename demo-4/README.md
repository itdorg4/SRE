# Demo 3 — The Same Monitoring, on Kubernetes

Same three pieces as before — **Node.js app → Prometheus → Grafana** — but running on
Kubernetes. The app code and metrics are identical to demo-2; what changes is **how the
pieces find and talk to each other**.

---

## What's different from docker-compose (the whole point)

| Concern | docker-compose (demo-2) | Kubernetes (demo-3) |
|---|---|---|
| **How targets are found** | Hard-coded `app:3000` in `prometheus.yml` | **Service discovery** — Prometheus asks the K8s API for pods to scrape |
| **Scaling** | one container | `replicas: 2+`, each pod scraped separately |
| **Config** | a file on disk | a **ConfigMap** mounted into the pod |
| **Permissions** | none | **RBAC** — Prometheus needs a ServiceAccount to read the API |
| **Networking** | compose DNS (`prometheus`) | **Services** + cluster DNS (`prometheus.monitoring.svc`) |
| **Exposing UIs** | host port map `3001:3000` | **NodePort / Ingress / port-forward** |

The key mental shift: **you don't list targets anymore.** Pods come and go (deploys,
autoscaling, crashes). Prometheus **discovers** them dynamically via
`kubernetes_sd_configs` and keeps the ones tagged with a scrape annotation.

---

## Files

```
k8s/
  00-namespace.yaml         # monitoring namespace
  10-app.yaml               # Node app Deployment (2 replicas) + Service + scrape annotations
  20-prometheus-rbac.yaml   # ServiceAccount + ClusterRole so Prometheus can discover pods
  21-prometheus-config.yaml # ConfigMap: prometheus.yml with kubernetes_sd + relabeling
  22-prometheus.yaml        # Prometheus Deployment + Service
  30-grafana.yaml           # Grafana Deployment + Service (NodePort 30001)
```

---

## How discovery works (the annotation trick)

The app pods carry:

```yaml
annotations:
  prometheus.io/scrape: "true"
  prometheus.io/port: "3000"
  prometheus.io/path: "/metrics"
```

Prometheus lists **all** pods, then `relabel_configs` **keep** only those with
`prometheus.io/scrape: "true"` and rewrites the address/port/path from the annotations.
Add a new service with those three annotations and it starts being scraped
automatically — no Prometheus config change.

---

## Deep dive: `20-prometheus-rbac.yaml` (why Prometheus needs permissions)

**The problem it solves:** For discovery to work, Prometheus must *ask the Kubernetes
API* "give me the list of all pods." But Kubernetes denies API access by default —
a pod can't read cluster state just because it wants to. So we must **grant** that
access. That is what this file does, in three linked objects:

### Step 1 — `ServiceAccount` (an identity for Prometheus)
```yaml
kind: ServiceAccount
metadata:
  name: prometheus
  namespace: monitoring
```
A ServiceAccount is **who the pod is** when it talks to the API — like a username for a
workload. On its own it has almost no permissions. In `22-prometheus.yaml` the
Deployment says `serviceAccountName: prometheus`, which makes the Prometheus pod *log
in as* this identity. Kubernetes auto-mounts a token for it into the pod.

### Step 2 — `ClusterRole` (a set of permissions)
```yaml
kind: ClusterRole
rules:
  - apiGroups: [""]
    resources: ["nodes", "services", "endpoints", "pods"]
    verbs: ["get", "list", "watch"]
```
A ClusterRole is **what may be done** — here, read-only (`get`/`list`/`watch`) on
`pods`, `services`, `endpoints`, `nodes`. That's exactly the set `kubernetes_sd_configs`
reads to discover scrape targets. It's a **Cluster**Role (not a namespaced `Role`)
because discovery looks across the *whole* cluster, not just the `monitoring` namespace.
Note it grants **read-only** — Prometheus can never modify anything.

### Step 3 — `ClusterRoleBinding` (glue the identity to the permissions)
```yaml
kind: ClusterRoleBinding
roleRef:
  kind: ClusterRole
  name: prometheus            # <- the permissions from Step 2
subjects:
  - kind: ServiceAccount
    name: prometheus          # <- the identity from Step 1
    namespace: monitoring
```
A ClusterRole and a ServiceAccount do nothing until you **connect** them. The binding
says: *"the `prometheus` ServiceAccount is allowed to do everything the `prometheus`
ClusterRole permits."*

**In one sentence:** ServiceAccount = *who*, ClusterRole = *what's allowed*,
ClusterRoleBinding = *who gets what*. Remove any one and discovery fails with
`403 Forbidden` in the Prometheus logs.

```
 ServiceAccount ──(bound by)── ClusterRoleBinding ──(references)── ClusterRole
   "prometheus"                                                    read pods/svc/...
        │                                                                 
        └── used by the Prometheus pod (serviceAccountName in file 22)    
```

---

## Deep dive: `22-prometheus.yaml` (running Prometheus itself)

This file actually **runs** Prometheus and exposes it. Two objects: a Deployment (the
pod) and a Service (a stable address for it).

### Step 1 — the Deployment
```yaml
kind: Deployment
spec:
  replicas: 1
  template:
    spec:
      serviceAccountName: prometheus     # (A) log in as the RBAC identity
      containers:
        - name: prometheus
          image: prom/prometheus:latest
          args:
            - "--config.file=/etc/prometheus/prometheus.yml"   # (B) which config to load
          ports:
            - containerPort: 9090        # (C) Prometheus' web/API port
          volumeMounts:
            - name: config
              mountPath: /etc/prometheus  # (D) where the config appears inside the pod
      volumes:
        - name: config
          configMap:
            name: prometheus-config       # (E) the ConfigMap from file 21
```
Read it as a chain:
- **(A)** `serviceAccountName: prometheus` attaches the identity from file 20 — this is
  what makes discovery *allowed*. Without it, the pod runs as `default` and gets `403`.
- **(E) → (D) → (B)** The `prometheus-config` ConfigMap (file 21) is mounted as a
  **volume** at `/etc/prometheus`, so the key `prometheus.yml` becomes the file
  `/etc/prometheus/prometheus.yml`, which is exactly the path `--config.file` points to.
  This is the standard K8s pattern: **config lives in a ConfigMap, mounted into the
  pod** — change the ConfigMap, restart the pod, new config. No rebuilding the image.
- **(C)** `containerPort: 9090` documents that Prometheus listens on 9090.

### Step 2 — the Service
```yaml
kind: Service
metadata:
  name: prometheus
spec:
  selector:
    app: prometheus          # routes to pods with label app=prometheus
  ports:
    - port: 9090
      targetPort: 9090
```
A pod's IP changes every time it restarts, so you never talk to a pod directly. A
**Service** gives it a **stable name + virtual IP**. Because it's named `prometheus` in
the `monitoring` namespace, anything in the cluster can reach it at:

```
http://prometheus:9090                              # same namespace
http://prometheus.monitoring.svc.cluster.local:9090 # fully-qualified
```

The `selector: app=prometheus` is how the Service knows which pod(s) to forward to — it
matches the pod labels from the Deployment's template. This is exactly the address you
give Grafana as its Prometheus data source.

**How files 20 → 21 → 22 fit together:**
1. **20** grants the identity permission to read the API.
2. **21** holds the config that *tells* Prometheus to use that permission (`kubernetes_sd`).
3. **22** runs Prometheus as that identity, mounts that config, and publishes a stable
   address for Grafana to query.

---

## Run it locally (kind or minikube)

Because the image is built locally, you must load it into the cluster (there's no
registry pull).

```bash
# 1. Build the app image from demo-2
cd ../demo-2
docker build -t demo-2-app:latest .

# 2. Load it into your local cluster
kind load docker-image demo-2-app:latest              # for kind
# minikube image load demo-2-app:latest               # for minikube

# 3. Apply all manifests
cd ../demo-3
kubectl apply -f k8s/

# 4. Watch it come up
kubectl -n monitoring get pods -w
```

## Access the UIs

```bash
# Grafana (also available via NodePort 30001)
kubectl -n monitoring port-forward svc/grafana 3001:3000
#   -> http://localhost:3001   (admin / admin)

# Prometheus
kubectl -n monitoring port-forward svc/prometheus 9090:9090
#   -> http://localhost:9090   Status -> Targets should show the app pods
```

In Grafana add the data source URL:

```
http://prometheus.monitoring.svc.cluster.local:9090
```

(Grafana and Prometheus are in the same namespace, so `http://prometheus:9090` also works.)

Generate traffic:

```bash
kubectl -n monitoring port-forward svc/node-app 8080:3000
curl http://localhost:8080/work
```

Percentile query (now aggregated across BOTH pods — this is why you `sum by (le)`):

```promql
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))
```

---

## How this is REALLY done in production

Hand-rolling Prometheus like the above is great for learning, but real clusters almost
always use the **Prometheus Operator**, installed via the
**`kube-prometheus-stack`** Helm chart:

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace
```

That one command gives you:

- **Prometheus + Grafana + Alertmanager**, pre-wired
- **Grafana pre-loaded** with cluster/node/pod dashboards (no manual import)
- **node-exporter** on every node + **kube-state-metrics** (the demo-1 layer, automatic)
- **CRDs** that replace the annotation trick with cleaner objects:
  - **`ServiceMonitor`** / **`PodMonitor`** — declaratively say "scrape this Service" (see below)
  - **`PrometheusRule`** — recording rules (pre-computed p95) and alert rules, as YAML

Instead of annotations, you'd ship a `ServiceMonitor` alongside your app:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: node-app
  namespace: monitoring
  labels:
    release: monitoring          # matches the kube-prometheus-stack selector
spec:
  selector:
    matchLabels:
      app: node-app              # picks the Service from 10-app.yaml
  endpoints:
    - port: http                 # the named Service port
      path: /metrics
      interval: 15s
```

The Operator watches for `ServiceMonitor` objects and **regenerates Prometheus's config
automatically** — you never edit `prometheus.yml` by hand again.

### So the progression across the three demos

1. **demo-1** — host metrics (node-exporter) on one box, static config.
2. **demo-2** — app metrics (prom-client) via docker-compose, still static config.
3. **demo-3** — same app on K8s with **dynamic discovery**; production = **kube-prometheus-stack** + `ServiceMonitor` + `PrometheusRule`.

Same metrics, same `histogram_quantile()` queries — only the **plumbing that finds the
targets** gets more automated as you scale up.
```
