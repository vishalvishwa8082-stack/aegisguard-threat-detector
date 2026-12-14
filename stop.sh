#!/bin/bash
fuser -k 8000/tcp 2>/dev/null
killall -9 collector sleep start.sh 2>/dev/null
pkill -9 -f "detector.py|simulator.py|uvicorn" 2>/dev/null
echo "🛑 AegisGuard stopped cleanly."
