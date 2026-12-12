#!/usr/bin/env bash
set -euo pipefail
shopt -s nullglob
files=(*.fas)
if (( ${#files[@]} == 0 )); then echo 'Žádné soubory .fas'; exit 1; fi
for file in "${files[@]}"; do
  mafft --auto --reorder --anysymbol "$file" > "$file.aln"
done
