import json, os, subprocess
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="AegisGuard — Hybrid C++/ML Threat Detector")
ALERTS_FILE = "../logs/alerts.jsonl"
sim_process = None

@app.get("/api/events")
def get_events():
    if not os.path.exists(ALERTS_FILE):
        return {"events": [], "total": 0, "anomalies": 0, "sim_running": False}
    with open(ALERTS_FILE, "r") as f:
        lines = f.readlines()
    events = [json.loads(line) for line in lines[-60:]]
    anomalies = sum(1 for e in events if e.get("is_anomaly"))
    return {
        "events": list(reversed(events)),
        "total": len(lines),
        "anomalies": anomalies,
        "sim_running": sim_process is not None and sim_process.poll() is None
    }

@app.post("/api/simulator/{action}")
def control_simulator(action: str):
    global sim_process
    if action == "start":
        if sim_process is None or sim_process.poll() is None:
            sim_process = subprocess.Popen(["../venv/bin/python", "simulator.py"])
        return {"status": "started"}
    elif action == "stop":
        if sim_process and sim_process.poll() is None:
            sim_process.terminate()
            sim_process = None
        return {"status": "stopped"}
    elif action == "clear":
        open(ALERTS_FILE, "w").close()
        return {"status": "cleared"}

@app.get("/", response_class=HTMLResponse)
def index():
    return """<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>AegisGuard | C++17 & ML Threat Detector</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
body{font-family:system-ui,sans-serif;background:#0b0f19;color:#e2e8f0;margin:0}
header{background:#131a2a;border-bottom:1px solid #232d42;padding:20px 30px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}
button{cursor:pointer;border:none;padding:10px 16px;border-radius:8px;font-weight:600;margin-left:8px}
.start{background:#10b981;color:#052e16}.stop{background:#f43f5e;color:#fff}.clear{background:#334155;color:#fff}
.wrap{max-width:1200px;margin:20px auto;padding:0 20px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:15px;margin-bottom:20px}
.card{background:#131a2a;border:1px solid #232d42;border-radius:10px;padding:18px}
table{width:100%;border-collapse:collapse;font-family:monospace;font-size:13px;background:#131a2a}
th,td{padding:10px;text-align:left;border-bottom:1px solid #232d42}
tr.anomaly{background:rgba(244,63,94,0.15);color:#fda4af}tr.normal{color:#6ee7b7}
</style></head><body>
<header><div><h2 style="margin:0">🛡️ AegisGuard: Hybrid C++17 & ML Threat Detector</h2>
<small style="color:#94a3b8">Vishal Vishwakarma • B.Tech CSE | Systems & AI Security</small></div>
<div><button class="start" onclick="cmd('start')">▶ Start Simulation</button>
<button class="stop" onclick="cmd('stop')">⏹ Stop</button>
<button class="clear" onclick="cmd('clear')">🧹 Clear</button></div></header>
<div class="wrap"><div class="grid">
<div class="card"><div>Total Logs</div><h2 id="total">0</h2></div>
<div class="card"><div>Threats Detected</div><h2 id="anomalies" style="color:#f43f5e">0</h2></div>
<div class="card"><div>Status</div><h2 id="st">Idle</h2></div></div>
<div class="card" style="margin-bottom:20px"><canvas id="c" height="70"></canvas></div>
<table><thead><tr><th>Time</th><th>Status</th><th>IP</th><th>Burst/5s</th><th>Score</th><th>Log</th></tr></thead>
<tbody id="rows"></tbody></table></div>
<script>
const ch=new Chart(document.getElementById('c'),{type:'line',data:{labels:[],datasets:[{label:'Events/5s',data:[],borderColor:'#38bdf8',fill:true,backgroundColor:'rgba(56,189,248,0.1)'}]}});
async function cmd(a){await fetch('/api/simulator/'+a,{method:'POST'});refresh();}
async function refresh(){const r=await(await fetch('/api/events')).json();
document.getElementById('total').innerText=r.total;document.getElementById('anomalies').innerText=r.anomalies;
document.getElementById('st').innerText=r.sim_running?'🟢 Running':'⚪ Stopped';
const rev=[...r.events].reverse().slice(-25);ch.data.labels=rev.map(e=>e.timestamp);ch.data.datasets[0].data=rev.map(e=>e.velocity);ch.update('none');
document.getElementById('rows').innerHTML=r.events.map(e=>`<tr class="${e.is_anomaly?'anomaly':'normal'}"><td>${e.timestamp}</td><td>${e.is_anomaly?'🚨 ANOMALY':'✅ NORMAL'}</td><td>${e.ip}</td><td>${e.velocity}</td><td>${e.anomaly_score}</td><td>${e.raw}</td></tr>`).join('');}
setInterval(refresh,1000);refresh();
</script></body></html>"""
