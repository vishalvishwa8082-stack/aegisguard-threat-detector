#!/bin/bash
BASE_DIR="$HOME/log-anomaly-detector"

cleanup() {
    echo -e "\n[SYSTEM] Stopping AegisGuard..."
    pkill -9 -f "detector.py|collector|uvicorn|simulator.py" 2>/dev/null
    exit 0
}
trap cleanup SIGINT SIGTERM

echo "🚀 Starting AegisGuard..."
(cd "$BASE_DIR/ml_engine" && ../venv/bin/python detector.py > "$BASE_DIR/logs/ml.log" 2>&1) &
sleep 2
(cd "$BASE_DIR/cpp_engine" && ./collector > "$BASE_DIR/logs/cpp.log" 2>&1) &
(cd "$BASE_DIR/dashboard" && ../venv/bin/uvicorn app:app --host 127.0.0.1 --port 8000 > "$BASE_DIR/logs/web.log" 2>&1) &
sleep 3

echo "✅ Dashboard Ready: http://127.0.0.1:8000 (Press Ctrl+C to stop)"
xdg-open http://127.0.0.1:8000 >/dev/null 2>&1 &

sleep infinity &
wait $!
