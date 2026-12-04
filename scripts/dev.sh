#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
port=${VOCALIS_PORT:-3000}
.venv/bin/python -m vocalis.worker &
worker=$!
.venv/bin/python -m uvicorn vocalis.api:app --host "${VOCALIS_HOST:-127.0.0.1}" --port "$port" &
web=$!
cleanup() {
    kill "$worker" "$web" 2>/dev/null || true
    wait "$worker" "$web" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
wait -n "$worker" "$web"
