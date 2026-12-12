#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(python3 -c 'import json; print(json.load(open("tools/extension/package.json"))["version"])')
cli="$(command -v code || true)"
if [[ -z "$cli" ]]; then
    cli="$(find "$HOME/.vscode-remote" "$HOME/.vscode-server" /vscode -type f -path '*/bin/remote-cli/code' -print 2>/dev/null | head -n1 || true)"
fi
if [[ -z "$cli" ]]; then
    echo 'VS Code CLI zatím není dostupné. Spusť bash tools/install-explorer.sh v terminálu VS Code.' >&2
    exit 1
fi
if "$cli" --list-extensions --show-versions 2>/dev/null | grep -Fxi "peoblouk.bio-explorer@$version" >/dev/null; then
    echo 'Průzkumník je nainstalovaný.'
    exit 0
fi
vsix="/tmp/bio-explorer-$version.vsix"
python3 tools/package-explorer.py "$vsix"
"$cli" --install-extension "$vsix" --force
echo 'Průzkumník nainstalován. Pokud se neotevřel, použij Developer: Reload Window.'
