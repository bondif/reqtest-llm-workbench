#!/usr/bin/env bash
set -euo pipefail

# Host-process alternative for the pinned RESTestBench FastAPI service.
# PostgreSQL is local to WSL; the same RESTestBench backend code, OpenAPI,
# mutations, test executor, and evaluator are used. See README-host-runner.md.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/working/backend"
VENV="${REQTEST_FASTAPI_VENV:-/tmp/reqtest-fastapi-venv}"
PID_FILE="${REQTEST_FASTAPI_PID_FILE:-/tmp/reqtest-fastapi-uvicorn.pid}"
LOG_FILE="${REQTEST_FASTAPI_LOG_FILE:-/tmp/reqtest-fastapi-uvicorn.log}"
PORT="${REQTEST_FASTAPI_PORT:-8000}"

stop_backend() {
  if [[ -f "$PID_FILE" ]]; then
    pid="$(cat "$PID_FILE")"
    if kill -0 "$pid" 2>/dev/null; then
      kill "$pid" 2>/dev/null || true
      for _ in $(seq 1 50); do
        kill -0 "$pid" 2>/dev/null || break
        sleep 0.1
      done
      kill -9 "$pid" 2>/dev/null || true
    fi
    rm -f "$PID_FILE"
  fi
}

start_backend() {
  cd "$BACKEND_DIR"
  "$VENV/bin/alembic" upgrade head
  "$VENV/bin/python" app/initial_data.py
  nohup "$VENV/bin/uvicorn" app.main:app --host 0.0.0.0 --port "$PORT" \
    </dev/null >"$LOG_FILE" 2>&1 &
  echo "$!" > "$PID_FILE"
  for _ in $(seq 1 60); do
    if curl --silent --fail "http://127.0.0.1:$PORT/docs" >/dev/null; then
      return 0
    fi
    if ! kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
      cat "$LOG_FILE" >&2
      return 1
    fi
    sleep 0.5
  done
  cat "$LOG_FILE" >&2
  return 1
}

reset_database() {
  cd "$SCRIPT_DIR/working"
  db_user="$(sed -n 's/^POSTGRES_USER=//p' .env | head -n 1 | tr -d '\r\"')"
  db_name="$(sed -n 's/^POSTGRES_DB=//p' .env | head -n 1 | tr -d '\r\"')"
  db_password="$(sed -n 's/^POSTGRES_PASSWORD=//p' .env | head -n 1 | tr -d '\r\"')"
  PGPASSWORD="$db_password" psql -h localhost -U "$db_user" -d "$db_name" \
    -v ON_ERROR_STOP=1 -c 'DROP SCHEMA public CASCADE; CREATE SCHEMA public;' >/dev/null
}

case "${1:-}" in
  start)
    stop_backend
    pg_isready -h localhost -p 5432 >/dev/null
    start_backend
    ;;
  reset)
    stop_backend
    reset_database
    start_backend
    ;;
  stop)
    stop_backend
    ;;
  *)
    echo "Usage: $0 {start|reset|stop}" >&2
    exit 2
    ;;
esac
