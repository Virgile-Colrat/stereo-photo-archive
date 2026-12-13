# Stereoscopic Photo Archive

A public digital archive for historical stereoscopic anaglyph photographs.

## Architecture
- **GitHub Pages:** static website, search catalogue and lightweight WebP thumbnails.
- **Cloudflare R2 Standard:** full-resolution original photographs only.
- **CSV + JSON:** editable metadata source and browser catalogue.
- **Leaflet + OpenStreetMap:** geographical browsing for photographs with known coordinates.

This split keeps everyday thumbnail browsing off R2. R2 Class B reads are mainly used when a visitor downloads an original.

## Features
- Responsive photo gallery
- Search titles, descriptions, inscriptions, locations and keywords
- Theme and year filters
- Interactive map for photographs with known coordinates
- Individual photo details and full-resolution download buttons
- CSV-to-JSON metadata conversion helper
- Bulk thumbnail preparation and Cloudflare R2 uploader for Windows

## Setup guides
- [GitHub Pages deployment](docs/GITHUB_PAGES_SETUP.md)
- [Cloudflare R2 image storage and bulk upload](docs/CLOUDFLARE_R2_SETUP.md)

## Run locally
Requires Python 3. From the repository root:

```powershell
py -m http.server 8000
```

Open http://localhost:8000.

## Typical photo import workflow
1. Install Pillow: `py -m pip install Pillow`.
2. Run `py tools/prepare_images.py --source "D:\Your\all_images" --overwrite` to create WebP thumbnails in `assets/thumbnails/` and a metadata CSV.
3. Check the thumbnail-size report against GitHub Pages' 1 GB published-site limit; its monthly bandwidth limit is soft at 100 GB.
4. Fill in dates, locations, original slide inscriptions, descriptions, coordinates (only when known) and semicolon-separated keywords.
5. Upload full-resolution originals to R2 using `tools/upload_to_r2.ps1`.
6. Run `py tools/csv_to_json.py` to generate `data/photos.json`.
7. Commit `assets/thumbnails/`, `metadata-template.csv` and `data/photos.json` to GitHub. Do not commit full-resolution originals or API credentials.

See the setup guides for the full process.

## Metadata guidance
Use `exact`, `approximate`, `region`, or `unknown` for `location_precision`. Leave coordinates empty if unknown. Preserve the wording from the original glass slide in `inscription`; a searchable normalized place can go in `location`. Do not invent exact dates or coordinates.

## R2 usage and cost
The current Standard free allowance is 1 million Class A and 10 million Class B operations per month, plus 10 GB-month storage. R2 egress is free. This project serves thumbnails from GitHub Pages and fetches full-resolution R2 originals only when a visitor downloads them. R2 does not provide a hard monthly operation stop switch; monitor bucket metrics and configure an account-wide budget alert for notification.

See [current R2 pricing](https://developers.cloudflare.com/r2/pricing/).

## Rights
Before making the collection public or assigning a reuse licence, check the rights status of the historic photographs and modern scans/edits.
