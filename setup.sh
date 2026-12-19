#!/usr/bin/env bash
# One-time setup on a fresh Raspberry Pi OS (64-bit). Safe to re-run.
set -euo pipefail
cd "$(dirname "$0")"

SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"

echo "==> Installing system packages"
$SUDO apt-get update
$SUDO apt-get install -y python3 python3-venv python3-pip git curl

python3 -c 'import sys; assert sys.version_info >= (3, 11), f"need Python 3.11+, got {sys.version}"'
echo "==> Using $(python3 --version)"

echo "==> Creating virtualenv in .venv"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
  echo "==> Created .env. Edit it and set MAC_URL and PC_URL."
fi

echo "==> Done. Start with: ./run.sh"
