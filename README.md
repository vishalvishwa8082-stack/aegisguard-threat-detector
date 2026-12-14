# 🛡️ AegisGuard — Hybrid C++17 & Python ML Real-Time Threat Detector

A low-latency Intrusion Detection System (IDS) combining a **C++17** log ingestion engine with an unsupervised **Python (Scikit-Learn) Isolation Forest** anomaly detection model over **Linux Unix Domain Sockets**, paired with a real-time **FastAPI** observability dashboard.

## ⚙️ System Architecture
`Linux Auth Logs` ➔ `C++17 Log Tailer & Regex Parser` ➔ `Unix Domain Socket IPC (/tmp/log_anomaly.sock)` ➔ `Python Isolation Forest ML Engine` ➔ `FastAPI & Chart.js Web Dashboard`

## ⚡ Key Features
- **High-Speed C++17 Ingestion:** Monitors system logs in real time, extracts IP and authentication features via regex, and streams JSON payloads with sub-millisecond IPC overhead.
- **Unsupervised ML Anomaly Detection:** Uses Isolation Forest and sliding-window request velocity (`events/5s`) to detect SSH brute-force bursts without labeled attack data.
- **One-Click Portfolio Dashboard:** Interactive FastAPI web UI with live traffic graphs, real-time alert telemetry, and built-in attack simulation controls (`./start.sh` / `./stop.sh`).

## 🚀 Quick Start
```bash
./start.sh   # Launches ML engine, C++ collector, and opens Web UI at [http://127.0.0.1:8000](http://127.0.0.1:8000)
./stop.sh    # Cleanly terminates all background services
```
