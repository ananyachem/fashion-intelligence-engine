#!/usr/bin/env bash

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"
VENV_DIR="$BACKEND_DIR/.venv"
VENV_PYTHON="$VENV_DIR/bin/python"
PYTHON_COMMAND="${PYTHON_COMMAND:-python3}"
BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
  trap - EXIT INT TERM
  if [[ -n "$FRONTEND_PID" ]] && kill -0 "$FRONTEND_PID" 2>/dev/null; then
    kill "$FRONTEND_PID" 2>/dev/null || true
  fi
  if [[ -n "$BACKEND_PID" ]] && kill -0 "$BACKEND_PID" 2>/dev/null; then
    kill "$BACKEND_PID" 2>/dev/null || true
  fi
  wait "$FRONTEND_PID" 2>/dev/null || true
  wait "$BACKEND_PID" 2>/dev/null || true
}

trap cleanup EXIT INT TERM

if ! command -v "$PYTHON_COMMAND" >/dev/null 2>&1; then
  echo "Python 3 is required. Install Python 3.11+ and rerun 'make demo'." >&2
  exit 1
fi

if ! command -v npm >/dev/null 2>&1; then
  echo "Node.js and npm are required. Install Node.js 20+ and rerun 'make demo'." >&2
  exit 1
fi

if [[ ! -x "$VENV_PYTHON" ]]; then
  echo "Creating the backend virtual environment..."
  "$PYTHON_COMMAND" -m venv "$VENV_DIR"
fi

BACKEND_STAMP="$VENV_DIR/.requirements-installed"
if [[ ! -f "$BACKEND_STAMP" || "$BACKEND_DIR/requirements.txt" -nt "$BACKEND_STAMP" ]]; then
  echo "Installing backend dependencies..."
  "$VENV_PYTHON" -m pip install --disable-pip-version-check -r "$BACKEND_DIR/requirements.txt"
  touch "$BACKEND_STAMP"
fi

FRONTEND_STAMP="$FRONTEND_DIR/node_modules/.package-lock-installed"
if [[ ! -d "$FRONTEND_DIR/node_modules" || ! -f "$FRONTEND_STAMP" || "$FRONTEND_DIR/package.json" -nt "$FRONTEND_STAMP" || "$FRONTEND_DIR/package-lock.json" -nt "$FRONTEND_STAMP" ]]; then
  echo "Installing frontend dependencies..."
  (cd "$FRONTEND_DIR" && npm install --no-audit --no-fund)
  touch "$FRONTEND_STAMP"
fi

if [[ ! -f "$BACKEND_DIR/.env" ]]; then
  cp "$BACKEND_DIR/.env.example" "$BACKEND_DIR/.env"
fi

echo "Generating reproducible demo data..."
(cd "$BACKEND_DIR" && ENABLE_LIVE_COLLECTORS=false STRICT_LIVE=false "$VENV_PYTHON" cli.py run)

echo "Starting the API..."
(cd "$BACKEND_DIR" && exec env ENABLE_LIVE_COLLECTORS=false STRICT_LIVE=false "$VENV_PYTHON" -m uvicorn app.main:app --host 127.0.0.1 --port 8000) &
BACKEND_PID=$!

READY=false
for _ in {1..40}; do
  if ! kill -0 "$BACKEND_PID" 2>/dev/null; then
    echo "The backend exited before it became ready." >&2
    exit 1
  fi
  if "$VENV_PYTHON" -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/ready', timeout=1).read()" >/dev/null 2>&1; then
    READY=true
    break
  fi
  sleep 0.5
done

if [[ "$READY" != true ]]; then
  echo "The backend did not become ready at http://127.0.0.1:8000/ready." >&2
  exit 1
fi

echo "Starting the dashboard..."
(cd "$FRONTEND_DIR" && exec env BACKEND_URL=http://127.0.0.1:8000 npm run dev) &
FRONTEND_PID=$!

echo ""
echo "Dango Closet is starting at http://localhost:3000"
echo "API documentation: http://localhost:8000/docs"
echo "Press Ctrl+C to stop both servers."
echo ""

wait "$BACKEND_PID" "$FRONTEND_PID"
