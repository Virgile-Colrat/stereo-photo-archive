#!/usr/bin/env python3
"""Convert the archive metadata CSV into the JSON catalogue used by the website."""
import argparse
import csv
import json
import os
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]

def coordinate(value):
    value = (value or "").strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None

def public_url(key, base_url):
    key = (key or "").strip()
    if not key:
        return ""
    if key.startswith(("https://", "http://")):
        return key
    if not base_url:
        raise ValueError("An asset URL base is required when CSV contains R2 object keys. Set PUBLIC_ASSET_BASE_URL or pass --asset-base-url.")
    return base_url.rstrip("/") + "/" + quote(key.lstrip("/"), safe="/")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="metadata-template.csv", help="Input CSV")
    parser.add_argument("--output", default="data/photos.json", help="Output JSON")
    parser.add_argument("--asset-base-url", default=os.environ.get("PUBLIC_ASSET_BASE_URL", "https://pub-37082d9f5b794288b09c74739e7b3b60.r2.dev"),
                        help="Public R2 base URL, e.g. https://pub-xxxx.r2.dev")
    args = parser.parse_args()

    source = Path(args.input)
    target = Path(args.output)
    if not source.is_absolute():
        source = ROOT / source
    if not target.is_absolute():
        target = ROOT / target
    if not source.is_file():
        parser.error(f"CSV not found: {source}")

    records = []
    with source.open(newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            photo_id = (row.get("id") or "").strip()
            if not photo_id:
                continue
            try:
                thumbnail = (row.get("thumbnail") or "").strip()
                if not thumbnail.startswith(("http://", "https://")):
                    thumbnail = thumbnail.lstrip("./")
                image = public_url(row.get("original_key") or row.get("image"), args.asset_base_url)
            except ValueError as exc:
                parser.error(str(exc))
            records.append({
                "id": photo_id,
                "title": (row.get("title") or "").strip(),
                "date": (row.get("date") or "").strip(),
                "location": (row.get("location") or "").strip(),
                "latitude": coordinate(row.get("latitude")),
                "longitude": coordinate(row.get("longitude")),
                "location_precision": (row.get("location_precision") or "unknown").strip(),
                "inscription": (row.get("inscription") or "").strip(),
                "description": (row.get("description") or "").strip(),
                "keywords": [tag.strip() for tag in (row.get("keywords") or "").split(";") if tag.strip()],
                "thumbnail": thumbnail,
                "image": image,
                "download_filename": Path((row.get("original_key") or row.get("image") or photo_id)).name
            })

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(records)} photo records to {target}")

if __name__ == "__main__":
    main()
