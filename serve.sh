#!/usr/bin/env bash
# Serve the AIM Trust static site clone locally
PORT="${PORT:-8080}"
SITE_DIR="$(cd "$(dirname "$0")/aim-trust-site/aimindiatrust.org" && pwd)"

if [ ! -f "$SITE_DIR/index.html" ]; then
  echo "Error: Site not found at $SITE_DIR"
  echo "Run the mirror script first: ./mirror.sh"
  exit 1
fi

echo "Serving AIM Trust clone at http://localhost:$PORT"
echo "Site directory: $SITE_DIR"
cd "$SITE_DIR"
python3 -m http.server "$PORT"
