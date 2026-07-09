#!/usr/bin/env python3
"""Download missing CSS/JS assets and fix HTML paths for local serving."""

import os
import re
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

SITE_DIR = Path("/workspace/aim-trust-site/aimindiatrust.org")
BASE_URL = "https://aimindiatrust.org"
USER_AGENT = "Mozilla/5.0 (compatible; SiteClone/1.0)"

def clean_path(path: str) -> str:
    """Normalize asset path: strip query strings and URL encoding. Preserves ../ prefixes."""
    # Only clean asset files
    if not re.search(r'\.(css|js|woff2?|ttf|eot|svg|png|jpe?g|gif|webp|mp4|pdf)$', path, re.I):
        return path
    path = path.split("?")[0]
    path = path.replace("%3F", "?").split("?")[0]
    if path.endswith(".css.css"):
        path = path[:-4]
    if path.endswith(".js.js"):
        path = path[:-3]
    # Normalize relative paths only for assets (not ../nav links)
    while path.startswith("./"):
        path = path[2:]
    return path

def extract_assets_from_html(content: str) -> set:
    assets = set()
    patterns = [
        r'(?:href|src)=["\']([^"\']+\.(?:css|js|woff2?|ttf|eot|svg|png|jpg|jpeg|gif|webp))(?:\?[^"\']*|%3F[^"\']*)?["\']',
        r'url\(["\']?([^"\')\s]+\.(?:woff2?|ttf|eot|svg|png|jpg))["\']?\)',
    ]
    for pattern in patterns:
        for m in re.finditer(pattern, content, re.I):
            path = m.group(1)
            if not path.startswith(("http://", "https://", "data:", "//", "javascript")):
                assets.add(clean_path(path))
    return assets

def download_asset(rel_path: str) -> tuple:
    local_path = SITE_DIR / rel_path
    if local_path.exists() and local_path.stat().st_size > 0:
        return rel_path, "exists"

    url = f"{BASE_URL}/{rel_path}"
    local_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
        local_path.write_bytes(data)
        return rel_path, f"ok ({len(data)} bytes)"
    except Exception as e:
        return rel_path, f"FAIL: {e}"

def fix_html_paths(content: str) -> str:
    """Replace URL-encoded and query-string asset paths with clean local paths."""

    def replace_attr(m):
        attr, path = m.group(1), m.group(2)
        if path.startswith(("http://", "https://", "data:", "//", "javascript", "#", "mailto:", "tel:")):
            return m.group(0)
        # Only fix asset file paths, not navigation links
        if not re.search(r'\.(css|js|woff2?|ttf|eot|svg|png|jpe?g|gif|webp|mp4|pdf)$', path, re.I):
            return m.group(0)
        clean = clean_path(path)
        return f'{attr}="{clean}"'

    content = re.sub(
        r'(href|src)=["\']([^"\']+)["\']',
        replace_attr,
        content,
    )

    def replace_url(m):
        path = m.group(1)
        if path.startswith(("http://", "https://", "data:")):
            return m.group(0)
        if not re.search(r'\.(woff2?|ttf|eot|svg|png|jpe?g|gif)$', path, re.I):
            return m.group(0)
        clean = clean_path(path.strip("'\""))
        return f"url({clean})"

    content = re.sub(r'url\(([^)]+)\)', replace_url, content)
    return content

def main():
    print("=== Step 1: Collect all asset references ===")
    all_assets = set()
    html_files = list(SITE_DIR.rglob("*.html"))
    for html in html_files:
        content = html.read_text(errors="ignore")
        all_assets.update(extract_assets_from_html(content))

    # Add known critical assets
    critical = [
        "wp-content/themes/nonprofit-organization/style.css",
        "wp-content/themes/nonprofit-organization/css/bootstrap.css",
        "wp-content/themes/nonprofit-organization/css/animate.css",
        "wp-content/themes/nonprofit-organization/css/fontawesome-all.css",
        "wp-content/themes/nonprofit-organization/css/owl.carousel.css",
        "wp-content/themes/nonprofit-organization/css/media.css",
        "wp-content/themes/nonprofit-organization/css/woocommerce.css",
        "wp-content/themes/nonprofit-organization/js/navigation.js",
        "wp-content/themes/nonprofit-organization/js/owl.carousel.js",
        "wp-content/themes/nonprofit-organization/js/script.js",
        "wp-content/themes/nonprofit-organization/js/wow.js",
        "wp-includes/js/jquery/jquery.min.js",
        "wp-includes/js/jquery/jquery-migrate.min.js",
        "wp-includes/css/dist/block-library/style.min.css",
        "wp-includes/css/dashicons.min.css",
        "wp-content/plugins/smart-slider-3/Public/SmartSlider3/Application/Frontend/Assets/dist/smartslider.min.css",
        "wp-content/plugins/smart-slider-3/Public/SmartSlider3/Application/Frontend/Assets/dist/n2.min.js",
        "wp-content/plugins/smart-slider-3/Public/SmartSlider3/Application/Frontend/Assets/dist/smartslider-frontend.min.js",
        "wp-content/plugins/smart-slider-3/Public/SmartSlider3/Slider/SliderType/Simple/Assets/dist/ss-simple.min.js",
        "wp-content/plugins/smart-slider-3/Public/SmartSlider3/Slider/SliderType/Simple/Assets/dist/smartslider-backgroundanimation.min.js",
        "wp-content/plugins/smart-slider-3/Public/SmartSlider3/Widget/Autoplay/AutoplayImage/Assets/dist/w-autoplay.min.js",
        "wp-content/plugins/smart-slider-3/Public/SmartSlider3/Widget/Arrow/ArrowImage/Assets/dist/w-arrow-image.min.js",
        "wp-content/plugins/smart-slider-3/Public/SmartSlider3/Widget/Bullet/Assets/dist/w-bullet.min.js",
        "wp-content/plugins/smart-slider-3/Public/SmartSlider3/Widget/Bar/BarHorizontal/Assets/dist/w-bar-horizontal.min.js",
        "wp-content/plugins/tlp-team/assets/css/tlpteam.css",
        "wp-content/plugins/tlp-team/assets/css/tlp-el-team.min.css",
        "wp-content/plugins/tlp-team/assets/js/tlpteam.js",
        "wp-content/plugins/tlp-team/assets/js/rt-tooltip.js",
        "wp-content/plugins/tlp-team/assets/vendor/swiper/swiper.min.js",
        "wp-content/plugins/tlp-team/assets/vendor/swiper/swiper.min.css",
        "wp-content/plugins/tlp-team/assets/vendor/isotope/imagesloaded.pkgd.min.js",
        "wp-content/plugins/tlp-team/assets/vendor/pagination/pagination.min.js",
        "wp-content/plugins/tlp-team/assets/vendor/scrollbar/jquery.mCustomScrollbar.min.js",
        "wp-content/plugins/tlp-team/assets/vendor/actual-height/jquery.actual.min.js",
        "wp-content/plugins/tlp-team/assets/vendor/font-awesome/css/all.min.css",
        "wp-content/plugins/photo-video-gallery-master/css/bootstrap.css",
        "wp-content/plugins/photo-video-gallery-master/css/pvgm-effects.css",
        "wp-content/plugins/photo-video-gallery-master/lightbox/swipebox/swipebox.css",
        "wp-content/plugins/photo-video-gallery-master/lightbox/swipebox/jquery.swipebox.min.js",
        "wp-content/plugins/ultimate-gallery-master/css/global.css",
        "wp-content/plugins/wp-logo-showcase-responsive-slider-slider/assets/css/slick.css",
        "wp-content/plugins/wp-logo-showcase-responsive-slider-slider/assets/css/wpls-public.css",
        "wp-content/uploads/tlp-team/team-sc.css",
        "wp-content/fonts/1aaf85f0458b3cebb2512d5a990bd445.css",
        "wp-content/fonts/taviraj/ahcZv8Cj3ylylTXzTOYrUtFw.woff2",
        "wp-content/fonts/taviraj/ahcZv8Cj3ylylTXzTOcrUtFw.woff2",
        "wp-content/fonts/taviraj/ahcZv8Cj3ylylTXzTOkrUg.woff2",
        "wp-content/fonts/taviraj/ahcZv8Cj3ylylTXzTP0rUtFw.woff2",
        "wp-content/uploads/elementor/google-fonts/css/roboto.css",
        "wp-content/uploads/elementor/google-fonts/css/robotoslab.css",
        "wp-content/uploads/elementor/css/post-942.css",
        "wp-content/uploads/elementor/css/post-1147.css",
        "wp-content/uploads/elementor/css/post-1825.css",
        "wp-content/plugins/elementor/assets/css/frontend.min.css",
        "wp-content/plugins/tlp-team/assets/vendor/pagination/pagination.css",
        "wp-includes/js/comment-reply.min.js",
        "wp-includes/js/mediaelement/wp-mediaelement.min.css",
    ]
    all_assets.update(critical)

    print(f"Total assets to download: {len(all_assets)}")

    print("\n=== Step 2: Download assets ===")
    downloaded = failed = exists = 0
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(download_asset, a): a for a in sorted(all_assets)}
        for future in as_completed(futures):
            path, status = future.result()
            if status == "exists":
                exists += 1
            elif status.startswith("ok"):
                downloaded += 1
                print(f"  + {path}")
            else:
                failed += 1
                print(f"  ! {path}: {status}")

    print(f"\nDownloaded: {downloaded}, Already existed: {exists}, Failed: {failed}")

    print("\n=== Step 3: Fix HTML paths ===")
    fixed = 0
    for html in html_files:
        original = html.read_text(errors="ignore")
        updated = fix_html_paths(original)
        if updated != original:
            html.write_text(updated)
            fixed += 1
    print(f"Fixed {fixed} HTML files")

    # Count final assets
    css_count = len(list(SITE_DIR.rglob("*.css")))
    js_count = len(list(SITE_DIR.rglob("*.js")))
    print(f"\nFinal: {css_count} CSS files, {js_count} JS files")
    print("Done!")

if __name__ == "__main__":
    main()
