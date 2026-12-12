#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -d cviceni ]]; then mkdir cviceni; cp seed/* cviceni/; chmod -x cviceni/mafft.sh; fi
conda config --set channel_priority strict
conda config --add channels bioconda
conda config --add channels conda-forge
conda config --remove channels defaults 2>/dev/null || true
if ! conda env list | awk '{print $1}' | grep -qx test_project_env; then
  conda create -y -n test_project_env --override-channels -c conda-forge -c bioconda python=3.12
fi
conda init bash
