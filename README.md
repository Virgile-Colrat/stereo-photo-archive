# Stereoscopic Photo Archive

A public digital archive for historical stereoscopic anaglyph photographs.

## Features
- Responsive photo gallery
- Search titles, descriptions, inscriptions, locations and keywords
- Theme and year filters
- Interactive map for photographs with known coordinates
- Individual photo details and full-resolution download links
- CSV-to-JSON metadata conversion helper

## Run locally
Requires Python 3. From the repository root:

```bash
python -m http.server 8000
```

Open http://localhost:8000.

## Add photographs
1. Place web-sized thumbnails in `assets/thumbnails/`.
2. Keep full-resolution originals in object storage for the finished public archive. For a small prototype, local files can be placed in `assets/originals/`.
3. Add one row per photograph to `metadata-template.csv`.
4. Separate multiple keywords with semicolons (example: `Architecture;Street scene;Transport`).
5. Run `python tools/csv_to_json.py` to regenerate `data/photos.json`.

Each record supports an ID, title, date, location, coordinates, location precision, original slide inscription, description, keywords, thumbnail path and original-image URL.

Use `exact`, `approximate`, `region` or `unknown` for location precision. Leave coordinates empty if unknown; never invent a precise location from an ambiguous inscription.

## Hosting
The site is static and can be deployed to Cloudflare Pages or GitHub Pages. Keep large originals outside this Git repository. Measure the collection before selecting permanent object storage. Free storage allowances are limited; unlimited full-resolution public hosting with guaranteed zero cost is not realistic.

## Rights
Before publishing, check the rights status of the historic photographs and modern scans/edits. Choose a reuse licence only when you have the right to do so.
