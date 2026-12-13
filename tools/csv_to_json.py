#!/usr/bin/env python3
"""Convert metadata-template.csv into data/photos.json."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "metadata-template.csv"
TARGET = ROOT / "data" / "photos.json"

def coordinate(value):
    value = (value or "").strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None

records = []
with SOURCE.open(newline="", encoding="utf-8-sig") as file:
    for row in csv.DictReader(file):
        photo_id = (row.get("id") or "").strip()
        if not photo_id:
            continue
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
            "thumbnail": (row.get("thumbnail") or "").strip(),
            "image": (row.get("image") or "").strip(),
        })

TARGET.parent.mkdir(parents=True, exist_ok=True)
TARGET.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {len(records)} records to {TARGET}")
