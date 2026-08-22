#!/usr/bin/env bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "Starting TruthLens AI frontend on http://localhost:3000"
cd "$ROOT/frontend"

if [ ! -d "node_modules" ]; then
  npm install
fi

if [ ! -f ".env.local" ]; then
  cp .env.local.example .env.local
fi

npm run dev
