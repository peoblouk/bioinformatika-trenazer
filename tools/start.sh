#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
ready() { curl -fsS --max-time 2 http://127.0.0.1:8765/api/state | python3 -c 'import json,sys; sys.exit(0 if json.load(sys.stdin).get("version")==3 else 1)' 2>/dev/null; }
if ready; then exit 0; fi
if [[ -f .trainer.pid ]]; then
    pid=$(cat .trainer.pid)
    if [[ "$pid" =~ ^[0-9]+$ ]] && [[ -r "/proc/$pid/cmdline" ]] && tr '\0' ' ' < "/proc/$pid/cmdline" | grep -q 'python3 tools/panel.py'; then
        kill "$pid" 2>/dev/null || true
        for attempt in {1..20}; do kill -0 "$pid" 2>/dev/null || break; sleep 0.1; done
    fi
fi
nohup python3 tools/panel.py > .trainer.log 2>&1 < /dev/null &
echo $! > .trainer.pid
for attempt in {1..40}; do
    if ready; then printf 'Průzkumník: http://localhost:8765\n'; exit 0; fi
    sleep 0.25
done
cat .trainer.log >&2
exit 1
