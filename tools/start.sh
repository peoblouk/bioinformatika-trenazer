#!/usr/bin/env bash
# Compatibility with old instructions: no server or forwarded port.
set -eu
cd "$(dirname "$0")/.."
exec bash tools/install-explorer.sh
