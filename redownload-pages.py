#!/usr/bin/env python3
"""Re-download all pages from live site and fix for local serving."""

import os
import re
import time
import urllib.request
from pathlib import Path

SITE_DIR = Path("/workspace/aim-trust-site/aimindiatrust.org")
BASE = "https://aimindiatrust.org"
UA = "Mozilla/5.0 (compatible; SiteClone/1.0)"

PAGES = [
    "", "our-mission", "who-we-are", "our-thematic-areas", "our-impact",
    "what-we-do", "who-we-are/our-core-team", "our-objectives-values",
    "advisory-board", "adolescent-girls-empowerment-program", "hello-bitiya-manch",
    "integrated-child-development", "digital-learning-centre-dlc", "health-nutrition",
    "improving-lives-of-children", "climate-change-environmental-protection",
    "promotion-of-constitutional-values", "reproductive-health-nutrition-including-pandemic",
    "livelihood-intervention-among-women-farmers", "reports-and-publications",
    "aim-profile", "brochures-leaflets", "annual-audit-reports", "annual-reports",
    "fcra-return-audited-statement", "letter-and-govt-orders", "newsletter-posters",
    "best-practices", "video-bytes", "contact-us",
    "our-advisory-board/dr-abhijit-sarkar", "our-advisory-board/dr-amanpreet-kaur",
    "our-advisory-board/dr-shefali-srivastava", "our-advisory-board/mr-gaurav-mishra",
    "our-advisory-board/mr-praveen-upadhyay", "our-advisory-board/prof-sanjay-kumar",
    "our-advisory-board/santosh-kumar-samal",
]


def fetch_page(slug: str) -> str:
    url = f"{BASE}/{slug}/" if slug else f"{BASE}/"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def fix_page_html(html: str, page_slug: str) -> str:
    page_dir = SITE_DIR / page_slug if page_slug else SITE_DIR

    def to_relative(target_slug: str) -> str:
        """Convert a page slug to a relative path from page_dir."""
        target = SITE_DIR / target_slug if target_slug else SITE_DIR / "index.html"
        if target_slug:
            target = SITE_DIR / target_slug / "index.html"
        else:
            target = SITE_DIR / "index.html"
        rel = Path(os.path.relpath(target, page_dir))
        return str(rel).replace("\\", "/")

    def fix_url(url: str) -> str:
        url_no_frag = url.split("#")[0]
        fragment = url[len(url_no_frag):]

        clean = url_no_frag.split("?")[0].rstrip("/")

        if clean in (BASE, f"{BASE}/", ""):
            return to_relative("") + fragment

        if clean.startswith(BASE + "/"):
            path = clean[len(BASE) + 1:]
            # Asset paths - not pages
            if path.startswith(("wp-content/", "wp-includes/", "wp-admin/")):
                rel = Path(os.path.relpath(SITE_DIR / path, page_dir))
                return str(rel).replace("\\", "/") + fragment
            return to_relative(path) + fragment

        return url

    # Fix href and src attributes
    def replace_attr(m):
        attr, quote, url = m.group(1), m.group(2), m.group(3)
        if url.startswith(("javascript:", "mailto:", "tel:", "data:")):
            return m.group(0)
        if url.startswith("//"):
            if "aimindiatrust.org" in url:
                return f'{attr}={quote}{fix_url("https:" + url)}{quote}'
            return m.group(0)
        if url.startswith(("http://", "https://")):
            if "aimindiatrust.org" in url:
                return f'{attr}={quote}{fix_url(url)}{quote}'
            return m.group(0)
        return m.group(0)

    html = re.sub(r'(href|src)=(["\'])([^"\']+)\2', replace_attr, html)

    # Fix asset paths: remove query strings and %3F encoding
    def fix_asset(m):
        attr, quote, path = m.group(1), m.group(2), m.group(3)
        if path.startswith(("http", "data:", "javascript:", "//")):
            return m.group(0)
        clean = path.replace("%3F", "?").split("?")[0]
        if clean.endswith(".css.css"):
            clean = clean[:-4]
        return f'{attr}={quote}{clean}{quote}'

    html = re.sub(
        r'(href|src)=(["\'])([^"\']+\.(?:css|js|png|jpg|jpeg|gif|webp|svg|woff2?|ttf|eot|pdf|mp4))(?:\?[^"\']*|%3F[^"\']*)?\2',
        fix_asset, html, flags=re.I
    )

    # Fix url() in inline CSS - make font/asset paths relative
    def fix_css_url(m):
        url = m.group(1).strip("'\"")
        if url.startswith("https://aimindiatrust.org/"):
            path = url[len("https://aimindiatrust.org/"):]
            rel = Path(os.path.relpath(SITE_DIR / path, page_dir))
            return f"url({str(rel).replace(chr(92), '/')})"
        if url.startswith("//aimindiatrust.org/"):
            path = url[len("//aimindiatrust.org/"):]
            rel = Path(os.path.relpath(SITE_DIR / path, page_dir))
            return f"url({str(rel).replace(chr(92), '/')})"
        return m.group(0)

    html = re.sub(r'url\(([^)]+)\)', fix_css_url, html)

    return html


def main():
    print("Re-downloading and fixing all pages...")
    ok = fail = 0
    for slug in PAGES:
        try:
            html = fetch_page(slug)
            fixed = fix_page_html(html, slug)

            if slug:
                out = SITE_DIR / slug / "index.html"
            else:
                out = SITE_DIR / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(fixed)
            print(f"  + {slug or 'homepage'}")
            ok += 1
            time.sleep(0.3)
        except Exception as e:
            print(f"  ! {slug or 'homepage'}: {e}")
            fail += 1

    print(f"\nDone: {ok} pages OK, {fail} failed")
    print("Run: python3 fix-assets.py")


if __name__ == "__main__":
    main()
