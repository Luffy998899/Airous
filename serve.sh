#!/usr/bin/env bash
# Serve the AIM Trust static site clone locally
PORT="${PORT:-8080}"
export PORT

if [ ! -f "aim-trust-site/aimindiatrust.org/index.html" ]; then
  echo "Error: Site not found. Run ./mirror.sh first."
  exit 1
fi

# Ensure assets are downloaded
if [ ! -f "aim-trust-site/aimindiatrust.org/wp-content/themes/nonprofit-organization/style.css" ]; then
  echo "Downloading missing CSS/JS assets..."
  python3 fix-assets.py
fi

echo "Serving AIM Trust clone at http://localhost:$PORT"
python3 server.py
