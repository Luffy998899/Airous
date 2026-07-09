# AIM Trust Website Clone

A static mirror of [aimindiatrust.org](https://aimindiatrust.org/) — the AIM India Trust nonprofit website. This clone includes all pages, images, styles, scripts, PDFs, and videos from the original site.

## What's Included

- **Homepage** with image sliders, advisor profiles, and program highlights
- **All navigation pages**: Who We Are, What We Do, Our Impact, Reports & Publications, Contact Us, and more
- **233+ images** from the original site
- **Videos and PDFs** (annual reports, brochures, program documents)
- **Full styling** — Bootstrap theme, fonts, carousels, and gallery plugins

## Quick Start

### View the site locally

```bash
./serve.sh
```

Then open **http://localhost:8080** in your browser.

### Re-download from the live site

```bash
./mirror.sh
```

## Site Structure

```
aim-trust-site/
└── aimindiatrust.org/
    ├── index.html              # Homepage
    ├── who-we-are/             # About pages
    ├── what-we-do/             # Programs
    ├── our-impact/             # Impact stories
    ├── contact-us/             # Contact page
    ├── our-advisory-board/     # Advisor profiles
    └── wp-content/
        ├── uploads/            # All images, PDFs, videos
        ├── themes/             # Site theme CSS/JS
        └── plugins/            # Slider, gallery plugins
```

## Pages Mirrored

| Section | Pages |
|---------|-------|
| Who We Are | AIM Profile, Our Mission, Objectives & Values, Core Team, Advisory Board |
| What We Do | Integrated Child Development, Health & Nutrition, Adolescent Girls, Livelihood, Climate Change, Constitutional Values, DLC, Hello Bitiya Manch |
| Our Impact | All thematic impact pages |
| Reports | Annual Reports, Audit Reports, FCRA, Brochures, Newsletters, Video Bytes |
| Contact | Contact Us |

## Notes

- This is a **static snapshot** — forms and dynamic WordPress features won't work offline.
- External links (social media, feeds) still point to the original domain.
- To update content, re-run `./mirror.sh`.
