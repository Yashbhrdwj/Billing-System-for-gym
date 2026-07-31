#!/usr/bin/env bash
# ============================================================
#  Gym Billing System — Quick Launch (Linux / macOS)
#  Usage:  chmod +x scripts/run.sh && ./scripts/run.sh
# ============================================================

set -e

echo ""
echo "Checking Python..."
if ! command -v python3 &>/dev/null; then
    echo "[ERROR] python3 not found. Install from https://www.python.org"
    exit 1
fi
python3 --version

echo ""
echo "Installing / checking dependencies..."
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."
python3 -m pip install -r requirements.txt --quiet

echo ""
echo "Starting Gym Billing System..."
echo "Open in browser: http://localhost:5000"
echo "Login:  admin / admin123"
echo ""
echo "Press Ctrl+C to stop."
echo ""

cd app
python3 app.py
