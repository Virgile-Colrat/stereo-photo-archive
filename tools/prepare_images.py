#!/usr/bin/env python3
"""Generate web thumbnails and a metadata CSV from a folder of originals.

Original image files are never modified. WebP thumbnails are written to the GitHub Pages site; original object keys are recorded for R2.
"""
import argparse
import csv
import re
from pathlib import Path
from PIL import Image, ImageOps

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="Folder containing the original anaglyph images")
    parser.add_argument("--thumbnails", default="assets/thumbnails", help="Output folder for GitHub Pages WebP thumbnails")
    parser.add_argument("--csv", default="metadata-template.csv", help="Metadata CSV to create")
    parser.add_argument("--r2-prefix", default="", help="Optional R2 object prefix. Leave empty when originals are stored at the bucket root.")
    parser.add_argument("--overwrite", action="store_true", help="Replace an existing CSV")
    parser.add_argument("--max-width", type=int, default=720)
    parser.add_argument("--max-height", type=int, default=540)
    parser.add_argument("--quality", type=int, default=82)
    args = parser.parse_args()

    source = Path(args.source).expanduser().resolve()
    thumb_root = Path(args.thumbnails).expanduser().resolve()
    csv_path = Path(args.csv).expanduser().resolve()
    if not source.is_dir():
        parser.error(f"Source folder does not exist: {source}")
    if csv_path.exists() and not args.overwrite:
        parser.error(f"{csv_path} already exists. Use --overwrite only if you intend to replace it.")
    if args.max_width < 1 or args.max_height < 1 or not 1 <= args.quality <= 100:
        parser.error("Thumbnail dimensions must be positive and quality must be 1–100.")

    def natural_key(path):
        value = path.relative_to(source).as_posix().lower()
        return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", value)]

    images = sorted(
        (p for p in source.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED),
        key=natural_key
    )
    if not images:
        parser.error(f"No supported images found in {source}")

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    records = []
    original_bytes = 0
    thumbnail_bytes = 0
    for index, image_path in enumerate(images, start=1):
        relative = image_path.relative_to(source)
        thumb_relative = relative.with_suffix(".webp")
        thumb_path = thumb_root / thumb_relative
        thumb_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with Image.open(image_path) as source_image:
                image = ImageOps.exif_transpose(source_image)
                image.thumbnail((args.max_width, args.max_height), Image.Resampling.LANCZOS)
                if image.mode not in ("RGB", "RGBA"):
                    image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
                image.save(thumb_path, "WEBP", quality=args.quality, method=6)
            original_bytes += image_path.stat().st_size
            thumbnail_bytes += thumb_path.stat().st_size
        except Exception as exc:
            print(f"SKIP {relative}: {exc}")
            continue

        photo_id = f"SLIDE-{index:04d}"
        records.append({
            "id": photo_id,
            "title": image_path.stem,
            "date": "",
            "location": "",
            "latitude": "",
            "longitude": "",
            "location_precision": "unknown",
            "inscription": "",
            "description": "",
            "keywords": "",
            "thumbnail": (Path(args.thumbnails) / thumb_relative).as_posix().replace("\\", "/"),
            "original_key": "/".join(part for part in [args.r2_prefix.strip("/"), relative.as_posix()] if part)
        })
        print(f"[{len(records)}/{len(images)}] Thumbnail: {relative}")

    columns = ["id", "title", "date", "location", "latitude", "longitude",
               "location_precision", "inscription", "description", "keywords",
               "thumbnail", "original_key"]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(records)

    print()
    print(f"Found: {len(images)} images")
    print(f"Prepared: {len(records)} thumbnails")
    print(f"Original images: {original_bytes / 1_000_000_000:.3f} GB ({original_bytes / 1_000_000:.1f} MB)")
    print(f"Generated GitHub Pages thumbnails: {thumbnail_bytes / 1_000_000:.1f} MB")
    print(f"Local originals mapped to R2 object keys (not remotely verified): {original_bytes / 1_000_000_000:.3f} GB")
    prefix_label = args.r2_prefix.strip("/") or "(bucket root)"
    print(f"R2 object prefix: {prefix_label}")
    print(f"Thumbnail site size (must remain below GitHub Pages 1 GB published-site limit): {thumbnail_bytes / 1_000_000_000:.3f} GB")
    print(f"CSV written: {csv_path}")
    print(f"Thumbnail folder: {thumb_root}")
    if len(records) != len(images):
        print(f"WARNING: {len(images)-len(records)} images could not be processed; check messages above.")

if __name__ == "__main__":
    main()
