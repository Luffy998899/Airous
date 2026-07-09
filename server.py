#!/usr/bin/env python3
"""Static file server for AIM Trust site clone with proper MIME types and routing."""

import http.server
import mimetypes
import os
import sys
from pathlib import Path

SITE_DIR = Path(__file__).parent / "aim-trust-site" / "aimindiatrust.org"
PORT = int(os.environ.get("PORT", 8080))

# Ensure correct MIME types
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("font/woff", ".woff")
mimetypes.add_type("font/ttf", ".ttf")
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")


class AIMTrustHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE_DIR), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "public, max-age=3600")
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]

        # Serve index.html for directory paths
        if path.endswith("/") or (not Path(SITE_DIR, path.lstrip("/")).suffix):
            index = Path(SITE_DIR, path.lstrip("/"), "index.html")
            if index.exists():
                self.path = "/" + str(index.relative_to(SITE_DIR))
            elif path == "/" or path == "":
                self.path = "/index.html"

        # Handle %3F encoded paths (legacy wget artifacts)
        if "%3F" in self.path:
            clean = self.path.replace("%3F", "?").split("?")[0]
            if Path(SITE_DIR, clean.lstrip("/")).exists():
                self.path = clean

        return super().do_GET()

    def log_message(self, format, *args):
        status = args[1] if len(args) > 1 else ""
        if str(status).startswith("4") or str(status).startswith("5"):
            sys.stderr.write(f"[{status}] {args[0]}\n")


def main():
    if not (SITE_DIR / "index.html").exists():
        print(f"Error: Site not found at {SITE_DIR}")
        print("Run: python3 fix-assets.py && ./mirror.sh")
        sys.exit(1)

    os.chdir(SITE_DIR)
    server = http.server.HTTPServer(("", PORT), AIMTrustHandler)
    print(f"Serving AIM Trust clone at http://localhost:{PORT}")
    print(f"Site directory: {SITE_DIR}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")


if __name__ == "__main__":
    main()
