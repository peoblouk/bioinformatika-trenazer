#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
if [[ -f .trainer.pid ]] && kill -0 "$(cat .trainer.pid)" 2>/dev/null; then exit 0; fi
nohup python3 tools/panel.py > .trainer.log 2>&1 < /dev/null &
echo $! > .trainer.pid
