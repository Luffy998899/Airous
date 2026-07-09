#!/usr/bin/env bash
# Re-download the AIM Trust website from aimindiatrust.org
set -euo pipefail

SITE_DIR="$(cd "$(dirname "$0")" && pwd)/aim-trust-site"
mkdir -p "$SITE_DIR"
cd "$SITE_DIR"

echo "Mirroring https://aimindiatrust.org/ ..."
wget --mirror \
  --convert-links \
  --adjust-extension \
  --page-requisites \
  --no-parent \
  --domains aimindiatrust.org \
  --reject-regex '(feed|wp-json|xmlrpc|wp-admin|comments)' \
  --wait=0.3 \
  --user-agent="Mozilla/5.0 (compatible; SiteClone/1.0)" \
  -e robots=off \
  https://aimindiatrust.org/

echo "Removing duplicate wget query-string files..."
find aimindiatrust.org -type f -name '*\?*' -delete

echo "Done! Run ./serve.sh to view the site locally."
