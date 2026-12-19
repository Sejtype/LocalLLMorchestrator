#!/usr/bin/env bash
# Start the orchestrator using settings from .env
set -euo pipefail
cd "$(dirname "$0")"
set -a; [ -f .env ] && . ./.env; set +a
exec .venv/bin/uvicorn main:app --host "${HOST:-0.0.0.0}" --port "${PORT:-8000}"
