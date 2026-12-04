#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
command -v ffmpeg >/dev/null
python3 -m venv .venv
export CC=${VOCALIS_CC:-gcc}
export CXX=${VOCALIS_CXX:-g++}
export PIP_CACHE_DIR=${VOCALIS_PIP_CACHE:-/tmp/vocalis-pip}
.venv/bin/python -m pip install -r requirements-dev.txt
