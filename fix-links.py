#!/usr/bin/env python3
"""Fix internal navigation links across all HTML pages."""

import re
from pathlib import Path
from urllib.parse import urlparse

SITE_DIR = Path("/workspace/aim-trust-site/aimindiatrust.org")
BASE = "https://aimindiatrust.org"

# Map of page slugs to local paths
PAGE_SLUGS = [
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


def url_to_local(url: str, from_dir: Path) -> str:
    """Convert aimindiatrust.org URL to relative local path."""
    url = url.split("#")[0].split("?")[0].rstrip("/")
    if url in ("", BASE, f"{BASE}/"):
        slug = ""
    elif url.startswith(BASE):
        slug = url[len(BASE):].lstrip("/")
    elif url == "index.html" or url.endswith("/index.html"):
        return url  # already local
    else:
        return url  # external or already relative

    if slug:
        target = SITE_DIR / slug / "index.html"
        if not target.exists():
            # Try without index.html
            target2 = SITE_DIR / slug
            if not target2.exists():
                return f"{slug}/index.html"  # best guess
        rel = Path(os_path_relpath(from_dir, SITE_DIR / slug))
        return str(rel / "index.html") if rel != Path(".") else f"{slug}/index.html"
    else:
        # Homepage
        depth = len(from_dir.relative_to(SITE_DIR).parts)
        return "../" * depth + "index.html" if depth > 0 else "index.html"


def os_path_relpath(from_path: Path, to_path: Path) -> str:
    """Compute relative path from from_path's directory to to_path."""
    from_parts = list(from_path.parent.parts) if from_path.suffix else list(from_path.parts)
    to_parts = list(to_path.parts)

    # Find common prefix
    common = 0
    for a, b in zip(from_parts, to_parts):
        if a == b:
            common += 1
        else:
            break

    ups = len(from_parts) - common
    downs = to_parts[common:]
    result = [".."] * ups + downs
    return str(Path(*result)) if result else "."


def fix_links_in_html(html_path: Path) -> bool:
    content = html_path.read_text(errors="ignore")
    original = content
    from_dir = html_path.parent

    def replace_href(m):
        quote, url = m.group(1), m.group(2)
        if url.startswith(("javascript:", "mailto:", "tel:", "#", "data:")):
            return m.group(0)
        if url.startswith(("http://", "https://")):
            if BASE in url or url.startswith(BASE):
                local = url_to_local(url, from_dir)
                return f'href={quote}{local}{quote}'
            return m.group(0)  # external link, keep as-is
        # Fix broken index.html-only links using live site mapping
        return m.group(0)

    content = re.sub(r'href=(["\'])([^"\']+)\1', replace_href, content)

    # Fix href="index.html" in nav that should point to subpages
    # Use mapping from menu items
    nav_fixes = {
        'Vision and Mission': 'our-mission/index.html',
        'Who We are': 'who-we-are/index.html',
        'Thematic Areas': 'our-thematic-areas/index.html',
        'Our Impact': 'our-impact/index.html',
        'What We Do': 'what-we-do/index.html',
        'Core Team': 'who-we-are/our-core-team/index.html',
        'Objectives &#038; Values': 'our-objectives-values/index.html',
        'Objectives & Values': 'our-objectives-values/index.html',
        'Advisory Board': 'advisory-board/index.html',
        'Adolescent Girls Empowerment Program': 'adolescent-girls-empowerment-program/index.html',
        'Hello Bitiya Manch': 'hello-bitiya-manch/index.html',
        'Integrated Child Development': 'integrated-child-development/index.html',
        'Digital Learning Centre (DLC)': 'digital-learning-centre-dlc/index.html',
        'Health &#038; Nutrition': 'health-nutrition/index.html',
        'Health & Nutrition': 'health-nutrition/index.html',
        'Improving Lives of Children': 'improving-lives-of-children/index.html',
        'Climate Change &#038; Environmental Protection': 'climate-change-environmental-protection/index.html',
        'Promotion of Constitutional Values': 'promotion-of-constitutional-values/index.html',
        'Reproductive Health &#038; Nutrition including Pandemic.': 'reproductive-health-nutrition-including-pandemic/index.html',
        'Women livelihood initiatives': 'livelihood-intervention-among-women-farmers/index.html',
        'Knowledge Repository': 'reports-and-publications/index.html',
        'Organizational Profile': 'aim-profile/index.html',
        'Brochures &#038; Leaflets': 'brochures-leaflets/index.html',
        'Annual Audit Reports': 'annual-audit-reports/index.html',
        'Annual Reports': 'annual-reports/index.html',
        'FCRA Return &#038; Audited Statement': 'fcra-return-audited-statement/index.html',
        'LETTER &#038; Govt. ORDERS': 'letter-and-govt-orders/index.html',
        'Newsletter, Reports &#038; Posters': 'newsletter-posters/index.html',
        'Stories of Changes': 'best-practices/index.html',
        'Video Films of Aim Trust': 'video-bytes/index.html',
        'Contact Us': 'contact-us/index.html',
        'Read More': None,  # handled separately
    }

    for label, target in nav_fixes.items():
        if target is None:
            continue
        # Compute relative path from current file to target
        target_path = SITE_DIR / target
        rel = compute_relative(from_dir, target_path)
        pattern = rf'(<a href="index\.html"[^>]*>){re.escape(label)}(</a>)'
        content = re.sub(pattern, rf'\1{label}\2'.replace('index.html"', f'{rel}"'), content)
        # Simpler: replace the href before the label
        content = re.sub(
            rf'(<a )href="index\.html"([^>]*>)\s*{re.escape(label)}',
            rf'\1href="{rel}"\2{label}',
            content
        )

    if content != original:
        html_path.write_text(content)
        return True
    return False


def compute_relative(from_dir: Path, to_file: Path) -> str:
    """Relative path from from_dir to to_file."""
    from_parts = list(from_dir.relative_to(SITE_DIR).parts)
    to_parts = list(to_file.relative_to(SITE_DIR).parts)
    common = 0
    for a, b in zip(from_parts, to_parts):
        if a == b:
            common += 1
        else:
            break
    ups = len(from_parts) - common
    downs = to_parts[common:]
    parts = [".."] * ups + downs
    return "/".join(parts) if parts else to_file.name


def main():
    fixed = 0
    for html in SITE_DIR.rglob("*.html"):
        if fix_links_in_html(html):
            fixed += 1
            print(f"  Fixed: {html.relative_to(SITE_DIR)}")
    print(f"\nFixed links in {fixed} files")

if __name__ == "__main__":
    main()
