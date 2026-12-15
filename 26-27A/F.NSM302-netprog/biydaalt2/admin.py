import sqlite3, hashlib
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import threading

def add_user(db):
    username = input("New username: ").strip()
    password = input("New password: ").strip()
    pw_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
    with db:
        db.execute(
            "INSERT OR REPLACE INTO users (username, password_hash) VALUES (?, ?)",
            (username, pw_hash)
        )
    print(f"User '{username}' saved.")

def generate_report(db):
    summary = db.execute("""
        SELECT hostname, COUNT(*), ROUND(AVG(cpu), 2), MAX(cpu), ROUND(AVG(ram), 2), ROUND(AVG(disk), 2)
        FROM telemetry
        GROUP BY hostname
    """).fetchall()

    alerts = db.execute("""
        SELECT hostname, timestamp, risk_level, alert_details
        FROM telemetry
        WHERE risk_level != 'NORMAL'
        ORDER BY id DESC
    """).fetchall()

    lines = [
        "# Host Security & Telemetry Report",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n",
        "## 1. Host Resource Summary",
        "| Hostname | Samples | Avg CPU (%) | Peak CPU (%) | Avg RAM (%) | Avg Disk (%) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |"
    ]

    for r in summary:
        lines.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |")

    lines.extend([
        "\n## 2. Security Alerts",
        "| Timestamp | Hostname | Severity | Details |",
        "| :--- | :--- | :--- | :--- |"
    ])

    if alerts:
        for a in alerts:
            lines.append(f"| {a[1]} | {a[0]} | **{a[2]}** | {a[3]} |")
    else:
        lines.append("| - | - | NORMAL | No threshold violations recorded |")

    with open("report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("Saved report.md")

class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            page = DASHBOARD_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        elif self.path == "/api/data":
            try:
                data = get_dashboard_data()
                body = json.dumps(data, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
            except (sqlite3.Error, OSError) as error:
                body = json.dumps({"error": str(error)}).encode("utf-8")
                self.send_response(500)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

def get_dashboard_data():
    db = sqlite3.connect("database.db")
    db.row_factory = sqlite3.Row
    try:
        totals = db.execute("""
            SELECT COUNT(*) AS samples,
                   SUM(CASE WHEN risk_level != 'NORMAL' THEN 1 ELSE 0 END) AS alerts,
                   COUNT(DISTINCT hostname) AS hosts
            FROM telemetry
        """).fetchone()
        latest = db.execute("""
            SELECT t.hostname, t.timestamp, t.cpu, t.ram, t.disk,
                   t.risk_level, t.alert_details
            FROM telemetry t
            JOIN (
                SELECT hostname, MAX(id) AS id
                FROM telemetry
                GROUP BY hostname
            ) recent ON recent.id = t.id
            ORDER BY t.hostname
        """).fetchall()
        alerts = db.execute("""
            SELECT hostname, timestamp, risk_level, alert_details
            FROM telemetry
            WHERE risk_level != 'NORMAL'
            ORDER BY id DESC
            LIMIT 30
        """).fetchall()
    finally:
        db.close()

    hosts = []
    now = datetime.now()
    for row in latest:
        last_seen = datetime.strptime(row["timestamp"], "%Y-%m-%d %H:%M:%S")
        hosts.append({
            "hostname": row["hostname"],
            "timestamp": row["timestamp"],
            "status": "Connected" if (now - last_seen).total_seconds() <= 30 else "Stale",
            "cpu": row["cpu"],
            "ram": row["ram"],
            "disk": row["disk"],
            "risk": row["risk_level"],
            "details": row["alert_details"]
        })

    log_lines = []
    if os.path.exists("logs/server.log"):
        with open("logs/server.log", "r", encoding="utf-8") as log_file:
            log_lines = [line.rstrip() for line in log_file.readlines()[-40:]]

    return {
        "samples": totals["samples"] or 0,
        "alerts": totals["alerts"] or 0,
        "hosts": len(hosts),
        "connected": sum(host["status"] == "Connected" for host in hosts),
        "host_data": hosts,
        "recent_alerts": [dict(row) for row in alerts],
        "logs": log_lines
    }

def start_dashboard():
    server = ThreadingHTTPServer(("127.0.0.1", 51515), DashboardHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server

DASHBOARD_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Host Monitor</title>
<style>
body{font:15px Arial,sans-serif;max-width:1100px;margin:30px auto;padding:0 16px;background:#f4f6f8;color:#222}
h1{margin-bottom:4px}small,.muted{color:#666}
.cards{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0}
.card,section{background:white;border:1px solid #ddd;border-radius:6px;padding:14px}
.card{min-width:130px}.number{font-size:25px;font-weight:bold;margin-top:8px}
section{margin:14px 0;overflow-x:auto}
table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:8px;border-bottom:1px solid #eee}
th{background:#f7f7f7}pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:360px;overflow:auto}
#status{color:#666;margin-left:8px}
</style>
</head>
<body>
<h1>Host Security Monitor</h1>
<span class="muted">Live overview · refreshes every 5 seconds</span><span id="status"></span>
<div class="cards">
  <div class="card">Hosts seen<div class="number" id="hosts">0</div></div>
  <div class="card">Connected now<div class="number" id="connected">0</div></div>
  <div class="card">Telemetry samples<div class="number" id="samples">0</div></div>
  <div class="card">Alert samples<div class="number" id="alerts">0</div></div>
</div>
<section><h2>Hosts</h2>
<table><thead><tr><th>Host</th><th>Status</th><th>Last seen</th><th>CPU %</th><th>RAM %</th><th>Disk %</th><th>Risk</th><th>Details</th></tr></thead>
<tbody id="host-rows"></tbody></table></section>
<section><h2>Recent alerts</h2>
<table><thead><tr><th>Time</th><th>Host</th><th>Risk</th><th>Details</th></tr></thead>
<tbody id="alert-rows"></tbody></table></section>
<section><h2>Server logs (last 40 lines)</h2><pre id="logs"></pre></section>
<script>
function addCell(row,value){const cell=document.createElement("td");cell.textContent=value??"";row.appendChild(cell);}
function addRows(target,rows,fields){
  target.replaceChildren();
  for(const item of rows){const row=document.createElement("tr");for(const field of fields)addCell(row,item[field]);target.appendChild(row);}
}
async function refresh(){
  try{
    const response=await fetch("/api/data",{cache:"no-store"});
    const data=await response.json();
    if(!response.ok)throw new Error(data.error||"Request failed");
    for(const key of ["hosts","connected","samples","alerts"])
      document.getElementById(key).textContent=data[key];
    addRows(document.getElementById("host-rows"),data.host_data,
      ["hostname","status","timestamp","cpu","ram","disk","risk","details"]);
    addRows(document.getElementById("alert-rows"),data.recent_alerts,
      ["timestamp","hostname","risk_level","alert_details"]);
    document.getElementById("logs").textContent=data.logs.join("");
    document.getElementById("status").textContent="Updated "+new Date().toLocaleTimeString();
  }catch(error){document.getElementById("status").textContent="Update failed: "+error.message;}
}
refresh();
setInterval(refresh,5000);
</script>
</body>
</html>"""


if __name__ == "__main__":
    db = sqlite3.connect("database.db")
    dashboard = None
    try:
        while True:
            choice = input("\n[1] Add user  [2] Generate report  [3] Start dashboard  [4] Exit: ").strip()
            if choice == "1":
                add_user(db)
            elif choice == "2":
                generate_report(db)
            elif choice == "3":
                if dashboard is None:
                    dashboard = start_dashboard()
                    print("Dashboard running at http://127.0.0.1:51515")
                else:
                    print("Dashboard is already running at http://127.0.0.1:51515")
            elif choice == "4":
                break
    finally:
        if dashboard is not None:
            dashboard.shutdown()
            dashboard.server_close()
        db.close()