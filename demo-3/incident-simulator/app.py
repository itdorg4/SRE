import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone

from flask import Flask, Response, request, jsonify

ALERTMANAGER = os.environ.get("ALERTMANAGER_URL", "http://alertmanager:9093")

# P-severity model. Each maps to a color + human label used in the UI and email.
SEVERITIES = {
    "P1": {"label": "Critical", "color": "#e5484d",
           "desc": "Full outage / major customer impact. Page on-call immediately."},
    "P2": {"label": "High", "color": "#f46800",
           "desc": "Significant degradation. Urgent, but service partially works."},
    "P3": {"label": "Medium", "color": "#f5c518",
           "desc": "Minor / partial issue. Handle in business hours."},
    "P4": {"label": "Low", "color": "#3b82f6",
           "desc": "Cosmetic or informational. Track and schedule."},
}

app = Flask(__name__)


def post_to_alertmanager(alerts):
    data = json.dumps(alerts).encode()
    req = urllib.request.Request(
        ALERTMANAGER + "/api/v2/alerts",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        return resp.status


def build_alert(sev, summary, service, resolve=False):
    now = datetime.now(timezone.utc)
    meta = SEVERITIES[sev]
    alert = {
        "labels": {
            "alertname": "SimulatedIncident",
            "severity": sev,
            "priority": sev,
            "service": service,
            "source": "incident-simulator",
        },
        "annotations": {
            "summary": summary or f"{sev} {meta['label']} incident on {service}",
            "description": meta["desc"],
            "runbook_url": "http://localhost:8090",
        },
        "startsAt": now.isoformat(),
        "generatorURL": "http://localhost:8090",
    }
    # On resolve, endsAt = now. On fire, auto-resolve after 15m if not refreshed.
    alert["endsAt"] = now.isoformat() if resolve else (now + timedelta(minutes=15)).isoformat()
    return alert


@app.route("/fire", methods=["POST"])
def fire():
    body = request.get_json(force=True, silent=True) or {}
    sev = body.get("severity", "P3")
    if sev not in SEVERITIES:
        return jsonify({"error": f"unknown severity {sev}"}), 400
    service = body.get("service", "demo-app")
    summary = body.get("summary", "")
    alert = build_alert(sev, summary, service, resolve=False)
    status = post_to_alertmanager([alert])
    return jsonify({"status": "fired", "severity": sev, "am_status": status})


@app.route("/resolve", methods=["POST"])
def resolve():
    body = request.get_json(force=True, silent=True) or {}
    sev = body.get("severity", "P3")
    if sev not in SEVERITIES:
        return jsonify({"error": f"unknown severity {sev}"}), 400
    service = body.get("service", "demo-app")
    summary = body.get("summary", "")
    alert = build_alert(sev, summary, service, resolve=True)
    status = post_to_alertmanager([alert])
    return jsonify({"status": "resolved", "severity": sev, "am_status": status})


@app.route("/")
def index():
    return Response(INDEX_HTML, mimetype="text/html")


INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Incident Simulator — SRE Lab</title>
<style>
  :root { --bg:#0f1419; --panel:#1a212b; --border:#2c3645; --text:#d7e0ea; --muted:#8b9bb0; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--text); line-height:1.6;
         font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; }
  .wrap { max-width:760px; margin:0 auto; padding:36px 20px 80px; }
  h1 { font-size:26px; margin:0 0 4px; }
  p.sub { color:var(--muted); margin:0 0 24px; }
  .field { margin:14px 0; }
  label { display:block; font-size:13px; color:var(--muted); margin-bottom:6px; }
  input { width:100%; padding:10px 12px; border-radius:8px; border:1px solid var(--border);
          background:#0b0f14; color:var(--text); font-size:15px; }
  .grid { display:grid; grid-template-columns:repeat(2,1fr); gap:14px; margin:22px 0; }
  .sev { border:1px solid var(--border); border-radius:12px; padding:18px; background:var(--panel);
         border-left-width:5px; }
  .sev h3 { margin:0 0 2px; font-size:20px; }
  .sev small { color:var(--muted); display:block; margin-bottom:14px; min-height:38px; }
  .btns { display:flex; gap:8px; }
  button { flex:1; padding:10px; border-radius:8px; border:none; cursor:pointer;
           font-size:14px; font-weight:600; }
  .fire { color:#fff; }
  .resolve { background:#2c3645; color:var(--text); }
  button:hover { filter:brightness(1.1); }
  #log { margin-top:26px; background:#0b0f14; border:1px solid var(--border); border-radius:10px;
         padding:14px 16px; font-family:monospace; font-size:13px; min-height:60px; white-space:pre-wrap; }
  a { color:#3b82f6; }
  .links { margin-top:20px; font-size:14px; color:var(--muted); }
</style>
</head>
<body>
<div class="wrap">
  <h1>🚨 Incident Simulator</h1>
  <p class="sub">Fire a P1–P4 incident. It's pushed to Alertmanager, which emails
     <b>itdefined.org4@gmail.com</b> — viewable in <a href="http://localhost:8025" target="_blank">Mailpit</a>.</p>

  <div class="field">
    <label>Service</label>
    <input id="service" value="demo-app">
  </div>
  <div class="field">
    <label>Summary (optional)</label>
    <input id="summary" placeholder="e.g. Checkout API returning 500s">
  </div>

  <div class="grid" id="sevgrid"></div>

  <div id="log">Ready. Click a severity to fire an incident…</div>

  <div class="links">
    <a href="http://localhost:8025" target="_blank">📬 Mailpit inbox</a> &nbsp;·&nbsp;
    <a href="http://localhost:9093" target="_blank">Alertmanager</a> &nbsp;·&nbsp;
    <a href="http://localhost:9090/alerts" target="_blank">Prometheus alerts</a>
  </div>
</div>

<script>
const SEV = {
  P1: {label:"Critical", color:"#e5484d", desc:"Full outage / major customer impact. Page on-call now."},
  P2: {label:"High",     color:"#f46800", desc:"Significant degradation. Urgent, partial service."},
  P3: {label:"Medium",   color:"#f5c518", desc:"Minor / partial issue. Business hours."},
  P4: {label:"Low",      color:"#3b82f6", desc:"Cosmetic or informational. Track and schedule."},
};
const grid = document.getElementById("sevgrid");
for (const [k,v] of Object.entries(SEV)) {
  const el = document.createElement("div");
  el.className = "sev";
  el.style.borderLeftColor = v.color;
  el.innerHTML = `<h3 style="color:${v.color}">${k} — ${v.label}</h3>
    <small>${v.desc}</small>
    <div class="btns">
      <button class="fire" style="background:${v.color}" onclick="send('/fire','${k}')">Fire ${k}</button>
      <button class="resolve" onclick="send('/resolve','${k}')">Resolve</button>
    </div>`;
  grid.appendChild(el);
}
async function send(path, severity) {
  const service = document.getElementById("service").value || "demo-app";
  const summary = document.getElementById("summary").value || "";
  const log = document.getElementById("log");
  log.textContent = `→ ${path} ${severity} …`;
  try {
    const r = await fetch(path, {method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({severity, service, summary})});
    const j = await r.json();
    const t = new Date().toLocaleTimeString();
    log.textContent = `[${t}] ${j.status.toUpperCase()} ${severity} (${service}) → Alertmanager HTTP ${j.am_status}\\n` + log.textContent;
  } catch(e) { log.textContent = "ERROR: " + e; }
}
</script>
</body>
</html>"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8090)
