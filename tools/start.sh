#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
if curl -fsS --max-time 2 http://127.0.0.1:8765/api/events >/dev/null 2>&1; then
  printf 'Výukový panel: http://localhost:8765\n'
  exit 0
fi
# If a previous version is running, only stop our recorded panel process.
if [[ -f .trainer.pid ]]; then
  pid=$(cat .trainer.pid)
  if [[ "$pid" =~ ^[0-9]+$ ]] && [[ -r "/proc/$pid/cmdline" ]] && tr '\0' ' ' < "/proc/$pid/cmdline" | grep -q 'python3 tools/panel.py'; then
    kill "$pid" 2>/dev/null || true
    sleep 0.4
  fi
fi
nohup python3 tools/panel.py > .trainer.log 2>&1 < /dev/null &
echo $! > .trainer.pid
for attempt in {1..30}; do
  if curl -fsS --max-time 1 http://127.0.0.1:8765/api/events >/dev/null 2>&1; then
    printf 'Výukový panel: http://localhost:8765\n'
    exit 0
  fi
  sleep 0.3
done
cat .trainer.log >&2
exit 1
