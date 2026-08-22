#!/usr/bin/env bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "Starting TruthLens AI backend on http://localhost:8000"
cd "$ROOT/backend"

if [ ! -d "venv" ]; then
  python3 -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt -q
else
  source venv/bin/activate
fi

mkdir -p data/uploads
uvicorn app.main:app --reload --port 8000 --host 0.0.0.0
