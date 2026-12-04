#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export VOCALIS_DATA
VOCALIS_DATA=$(mktemp -d /tmp/vocalis-browser.XXXXXX)
export VOCALIS_BROWSER_PASSWORD
VOCALIS_BROWSER_PASSWORD=$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(24))')
export VOCALIS_CHROMIUM=${VOCALIS_CHROMIUM:-/usr/bin/chromium}
export VOCALIS_STT_PROVIDER=${VOCALIS_STT_PROVIDER:-pocketsphinx}
port=${VOCALIS_BROWSER_PORT:-3041}
export VOCALIS_BROWSER_URL=http://127.0.0.1:$port
.venv/bin/python - <<'PY'
import os
from vocalis.seed import seed
from vocalis.store import create_admin
create_admin("Synthetic contact center", "browser@example.test", os.environ["VOCALIS_BROWSER_PASSWORD"])
seed("Synthetic contact center")
PY
.venv/bin/python -m uvicorn vocalis.api:app --host 127.0.0.1 --port "$port" > "$VOCALIS_DATA/web.log" 2>&1 &
web=$!
.venv/bin/python -m vocalis.worker > "$VOCALIS_DATA/worker.log" 2>&1 &
worker=$!
cleanup() {
  local outcome=$?
  kill "$web" "$worker" 2>/dev/null || true
  wait "$web" "$worker" 2>/dev/null || true
  if [ "$outcome" -eq 0 ]; then
    rm -rf -- "$VOCALIS_DATA"
  else
    printf 'Diagnostic logs: %s\n' "$VOCALIS_DATA"
  fi
}
trap cleanup EXIT
for attempt in {1..30}; do
  if ! kill -0 "$web" 2>/dev/null; then exit 1; fi
  if curl -fsS "$VOCALIS_BROWSER_URL/api/health" >/dev/null 2>&1; then break; fi
  sleep 0.2
done
.venv/bin/python tests/browser_smoke.py
kill "$web"
wait "$web" || true
.venv/bin/python -m uvicorn vocalis.api:app --host 127.0.0.1 --port "$port" >> "$VOCALIS_DATA/web.log" 2>&1 &
web=$!
for attempt in {1..30}; do
  if ! kill -0 "$web" 2>/dev/null; then exit 1; fi
  if curl -fsS "$VOCALIS_BROWSER_URL/api/health" >/dev/null 2>&1; then break; fi
  sleep 0.2
done
.venv/bin/python - <<'PY'
import os
import httpx
with httpx.Client(base_url=os.environ["VOCALIS_BROWSER_URL"]) as client:
    client.post("/api/login", json={"email": "browser@example.test", "password": os.environ["VOCALIS_BROWSER_PASSWORD"]}).raise_for_status()
    calls = client.get("/api/overview").json()["calls"]
    call = next(item for item in calls if item["label"] == "browser-synthetic.wav")
    assert client.get(f'/api/calls/{call["id"]}').json()["report"]["segments"]
    assert client.get("/api/actions").json()[0]["issue"] == "Refund messaging"
print("Server restart persistence passed")
PY
