#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
if [[ -d cviceni ]]; then
  backup=$(mktemp -d "${TMPDIR:-/tmp}/bio-trainer.XXXXXXXX")
  mv cviceni "$backup/cviceni"
  printf 'Původní cvičení zálohováno do %s/cviceni\n' "$backup"
fi
mkdir cviceni
cp seed/* cviceni/
chmod -x cviceni/mafft.sh
printf 'Cvičení obnoveno. Otevři nový terminál.\n'
