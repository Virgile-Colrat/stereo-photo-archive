# Stereoscopic Photo Archive

A public digital archive for historical stereoscopic anaglyph photographs.

## Features
- Responsive photographic gallery
- Search titles, descriptions, inscriptions, locations and keywords
- Theme and year filters
- Interactive map for photographs with known coordinates
- Individual photo details and full-resolution download buttons
- CSV-to-JSON metadata conversion helper
- Bulk thumbnail preparation and Cloudflare R2 uploader for Windows

## Project setup guides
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
2. Run `py tools/prepare_images.py --source "D:\Your\Anaglyphs" --overwrite` to create WebP thumbnails and a metadata CSV.
3. Fill in the date, location, original inscription, description, coordinates (only when known) and semicolon-separated keywords.
4. Upload originals and thumbnails to R2 using `tools/upload_to_r2.ps1`.
5. Set `PUBLIC_ASSET_BASE_URL` to the public R2 bucket URL and run `py tools/csv_to_json.py`.
6. Commit `metadata-template.csv` and `data/photos.json` to GitHub. Do not commit full-resolution originals or API credentials.

See the setup guides for the full process.

## Metadata guidance
Use `exact`, `approximate`, `region`, or `unknown` for `location_precision`. Leave coordinates empty if unknown. Preserve the wording from the original glass slide in `inscription`; a searchable normalized place can go in `location`. Do not invent exact dates or coordinates.

## Storage
The Git repository contains site code and metadata only. Photographs are stored separately in Cloudflare R2. R2's free Standard allowance is limited; see the [current pricing](https://developers.cloudflare.com/r2/pricing/). The managed `r2.dev` public endpoint is rate-limited and intended for testing, not as the long-term production endpoint.

## Rights
Before making the collection public or assigning a reuse licence, check the rights status of the historic photographs and modern scans/edits.
