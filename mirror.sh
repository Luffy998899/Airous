#!/usr/bin/env bash
# Full pipeline: mirror site, download pages, fix assets
set -euo pipefail

SITE_DIR="$(cd "$(dirname "$0")" && pwd)/aim-trust-site"
mkdir -p "$SITE_DIR"

echo "=== Step 1: Mirror media files (images, PDFs, videos) ==="
cd "$SITE_DIR"
wget --mirror \
  --convert-links \
  --adjust-extension \
  --page-requisites \
  --no-parent \
  --domains aimindiatrust.org \
  --reject-regex '(feed|wp-json|xmlrpc|wp-admin|comments)' \
  --accept-regex '\.(jpg|jpeg|png|gif|webp|pdf|mp4|woff2?|ttf|eot|svg)$' \
  --wait=0.2 \
  --user-agent="Mozilla/5.0 (compatible; SiteClone/1.0)" \
  -e robots=off \
  https://aimindiatrust.org/ 2>&1 | tail -5

echo "Removing duplicate wget query-string files..."
find aimindiatrust.org -type f -name '*\?*' -delete 2>/dev/null || true

echo ""
echo "=== Step 2: Download fresh HTML pages ==="
python3 "$(dirname "$0")/redownload-pages.py"

echo ""
echo "=== Step 3: Download CSS/JS and fix paths ==="
python3 "$(dirname "$0")/fix-assets.py"

echo ""
echo "Done! Run ./serve.sh to view the site."
