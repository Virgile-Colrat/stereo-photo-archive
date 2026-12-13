# Cloudflare R2 setup (Windows)

The archive uses:
- **GitHub Pages** for the website, JSON catalogue, and lightweight WebP thumbnails.
- **Cloudflare R2 Standard** for full-resolution original anaglyphs only.

This keeps routine gallery browsing off R2. R2 Class B operations are therefore mainly used when a visitor deliberately downloads an original.

Never commit R2 API keys, secrets, or rclone configuration files to GitHub.

## A. Bucket and public URL

The configured bucket is `stereo-photo-archive`, in Western Europe. Its current public development URL is:

`https://pub-37082d9f5b794288b09c74739e7b3b60.r2.dev`

The catalogue generator uses this as its default original-image host. The managed `r2.dev` endpoint is rate-limited and intended for development/testing. Before a widely used public launch, connect a domain you control to the bucket and change the default URL in `tools/csv_to_json.py` or pass `--asset-base-url`.

## B. Create a limited-scope R2 API token

1. In the Cloudflare dashboard, open **R2 → Manage R2 API Tokens**.
2. Create a token with **Object Read & Write** permissions, restricted to the `stereo-photo-archive` bucket.
3. Copy the Access Key ID and Secret Access Key when shown. The secret may only be shown once.
4. The Cloudflare Account ID for this bucket is the account identifier shown in the R2 S3 API endpoint. Do not confuse it with the secret key.

The upload script prompts for the access key and reads the secret as masked PowerShell input. It temporarily sets process environment variables and removes them at the end. Never paste either key into ChatGPT, GitHub, the CSV, or a source file.

## C. Prepare thumbnails and the metadata CSV

Install Python 3 and Pillow:

```powershell
py -m pip install Pillow
```

Clone the repository and run from its root:

```powershell
py tools/prepare_images.py --source "D:\Your\Anaglyphs" --overwrite
```

The script:
- scans JPG, PNG, WebP, TIFF and BMP images recursively;
- leaves original files unchanged;
- creates maximum 720×540 WebP thumbnails in `assets/thumbnails/`;
- creates a metadata CSV with one row per readable image;
- measures original storage size (for R2) and thumbnail size (for GitHub Pages).

The thumbnail files are **not uploaded to R2**. They are served as static site assets by GitHub Pages, so thumbnail views do not consume R2 Class B operations.

GitHub Pages has a 1 GB maximum published-site size and a soft 100 GB/month bandwidth limit. Check the reported thumbnail total before adding all thumbnails to the repository. If the total approaches 1 GB, stop and choose a different thumbnail host before committing them.

The `--overwrite` option replaces the sample metadata CSV. Do not use it after entering descriptions unless you have backed up your filled-in CSV.

## D. Fill in the metadata

Open `metadata-template.csv` in Excel or LibreOffice. Fill in:
- `date`: exact, approximate (e.g. `Circa 1910`), range, or `Unknown`;
- `location`: transcribe the slide's wording, then use a modern place name if you can identify it;
- `latitude` and `longitude`: coordinates only when sufficiently confident;
- `location_precision`: `exact`, `approximate`, `region`, or `unknown`;
- `inscription`: original wording, preserving spelling;
- `description`: a short explanation of the scene;
- `keywords`: semicolon-separated themes, for example `Architecture;Tramway;Street scene`.

Do not fill uncertain coordinates just to make every photograph appear on the map. A place name without coordinates is still searchable.

Do not change the `thumbnail` or `original_key` columns; they match the prepared files and R2 object keys.

## E. Upload full-resolution originals to R2

Install [rclone for Windows](https://rclone.org/downloads/) and verify it works:

```powershell
rclone version
```

Run from the repository root (replace the account ID):

```powershell
.\tools\upload_to_r2.ps1 -OriginalsDirectory "D:\Your\Anaglyphs" -BucketName "stereo-photo-archive" -AccountId "YOUR_CLOUDFLARE_ACCOUNT_ID"
```

If PowerShell blocks the script, run it for this session using:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\upload_to_r2.ps1 -OriginalsDirectory "D:\Your\Anaglyphs" -BucketName "stereo-photo-archive" -AccountId "YOUR_CLOUDFLARE_ACCOUNT_ID"
```

Enter the Access Key ID and Secret Access Key when prompted. Originals are uploaded into `originals/<relative path>`. The script copies files and does not delete anything from the source folder or R2.

Each ordinary original upload is a Class A `PutObject` operation. Multipart uploads and remote listing/check operations may add some operations, but a one-time collection of 2,000 images is far below the 1 million monthly Class A allowance in normal circumstances.

## F. Configure browser access (CORS)

The website downloads original files using browser `fetch()`, which requires CORS.

1. Upload at least one original to the bucket.
2. In the bucket, open **Settings → CORS Policy**.
3. Select the JSON editor.
4. Copy the contents of `r2-cors.json` and save.

The policy permits GET/HEAD from:
- `https://virgile-colrat.github.io`
- `http://localhost:8000`
- `http://127.0.0.1:8000`

If the site moves to a custom domain, add that exact origin to `AllowedOrigins`.

## G. Generate and preview the catalogue

The R2 public URL is already the default in `tools/csv_to_json.py`. After filling the CSV, run:

```powershell
py tools/csv_to_json.py
```

This creates `data/photos.json`. Thumbnail links point to GitHub Pages paths; original links point to R2.

Preview:

```powershell
py -m http.server 8000
```

Open [http://localhost:8000](http://localhost:8000). Check several thumbnails, map pins and original download buttons.

## H. Publish the thumbnails and catalogue

Commit the following to GitHub:
- `assets/thumbnails/`;
- completed `metadata-template.csv`;
- regenerated `data/photos.json`.

Do not commit full-resolution originals, R2 keys/secrets, or local rclone configuration. GitHub Pages automatically updates when the main branch changes.

## R2 operations: how this design keeps usage low

- Class A includes uploads (`PutObject`), copies and listings.
- Class B includes reads (`GetObject`) and object checks (`HeadObject`).
- This design keeps gallery thumbnails on GitHub Pages, not R2.
- The photo detail view shows the thumbnail; the original is fetched from R2 only when a visitor clicks Download.
- Each original download generally causes one R2 Class B GET request.

Standard R2 includes 1 million Class A and 10 million Class B operations per month. Operation overages are billed in rounded million-request units, so monitor usage rather than intentionally exceeding the allowance. See [R2 pricing](https://developers.cloudflare.com/r2/pricing/).

R2 has no bucket-level hard monthly Class A/Class B stop switch. Cloudflare budget alerts are notifications, not automatic R2 shutdown controls. Monitor **Bucket → Metrics** for Class A and Class B counts.
