# AIM Trust Website Clone

A fully functional static clone of [aimindiatrust.org](https://aimindiatrust.org/) with all styling, animations, images, and navigation working locally.

## Quick Start

```bash
./serve.sh
```

Open **http://localhost:8080** in your browser.

## What's Included

- **37 HTML pages** — homepage, all program pages, advisory board profiles, reports, contact
- **38 CSS + 31 JS files** — full theme, Bootstrap, animations (WOW.js), sliders (Smart Slider 3), carousels (Owl Carousel)
- **233+ images**, PDFs, and videos
- **Responsive design** — works on desktop and mobile (Bootstrap grid + media queries)
- **Animations** — scroll fade-ins (WOW.js), image slider transitions, preloader

## Full Rebuild

To re-download everything from the live site:

```bash
./mirror.sh
```

This runs three steps:
1. Mirror all media files (images, PDFs, videos, fonts)
2. Download fresh HTML pages with correct navigation links
3. Download CSS/JS assets and fix all paths for local serving

## Project Structure

```
├── serve.sh              # Start local server
├── server.py             # Python server with proper MIME types
├── mirror.sh             # Full rebuild pipeline
├── redownload-pages.py   # Download HTML from live site
├── fix-assets.py         # Download CSS/JS and fix paths
└── aim-trust-site/
    └── aimindiatrust.org/
        ├── index.html
        ├── who-we-are/
        ├── what-we-do/
        ├── our-advisory-board/
        ├── contact-us/
        └── wp-content/uploads/   # All media
```

## Pages

| Section | Pages |
|---------|-------|
| About | Homepage, Vision & Mission, Who We Are, Core Team, Objectives, Advisory Board |
| Programs | Child Development, Health & Nutrition, Adolescent Girls, DLC, Hello Bitiya, Climate Change, Constitutional Values, Livelihood |
| Resources | Annual Reports, Audit Reports, FCRA, Brochures, Newsletters, Videos |
| Contact | Contact Us + 7 advisor profile pages |

## Technical Notes

- Uses a custom Python server (`server.py`) for correct MIME types and directory routing
- All internal links use relative paths for offline browsing
- WordPress forms and AJAX features won't work offline (static snapshot)
- External links (social media, feeds) still point to the original domain
