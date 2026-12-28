#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if ! python3 -c "import socket; s=socket.socket(); exit(0 if s.connect_ex(('127.0.0.1', 8000)) == 0 else 1)" 2>/dev/null; then
  echo "Starting Quran Reels Studio Local Bridge Server..."
  python3 local_bridge.py &
  sleep 1.5
else
  echo "Local Bridge Server is already running on port 8000."
fi

URL="http://localhost:8000"
if command -v open >/dev/null 2>&1; then
  open "$URL"
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$URL" >/dev/null 2>&1 &
fi

wait
