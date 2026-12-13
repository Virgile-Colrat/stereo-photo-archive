# Cloudflare R2 setup (Windows)

This project uses GitHub Pages for the website and Cloudflare R2 for full-resolution originals and thumbnails. R2 credentials are used only on your own computer; **never commit API keys, secrets, or rclone configuration files to GitHub**.

## A. Create the R2 bucket

1. Open the [Cloudflare dashboard](https://dash.cloudflare.com/).
2. Choose **Storage & databases → R2 object storage**.
3. Complete the R2 subscription activation if prompted. R2 has a monthly free allowance, but usage beyond it is billable.
4. Create a Standard storage bucket named `stereo-photo-archive`.
5. Open the bucket's **Settings → Public access** and enable the managed `r2.dev` public URL for initial testing.
6. Copy the full public base URL shown by Cloudflare. It looks like `https://pub-....r2.dev`. Do not add a trailing slash.

Your current public development URL is `https://pub-37082d9f5b794288b09c74739e7b3b60.r2.dev`. The project uses this as its default image base URL. The `r2.dev` endpoint is rate-limited and intended for development/testing. Before promoting a widely used public archive, connect a domain you control to the bucket (for example `assets.yourdomain.example`) and override the asset base URL with that domain.

## B. Create a limited-scope R2 API token

1. In R2, open **Manage R2 API Tokens**.
2. Create a token with **Object Read & Write** permissions, restricted to the `stereo-photo-archive` bucket.
3. Copy the Access Key ID and Secret Access Key when shown. The secret may only be shown once.
4. Find your Cloudflare Account ID in the dashboard URL or account overview.

The upload script prompts for the access key and reads the secret as a masked PowerShell input. It temporarily sets process environment variables and removes them at the end. Never paste either key into ChatGPT, GitHub, the CSV, or a source file.

## C. Prepare your image folder

Install Python 3, then install Pillow:

```powershell
py -m pip install Pillow
```

Install rclone from [rclone.org/downloads](https://rclone.org/downloads/) and make sure `rclone` works from PowerShell:

```powershell
rclone version
```

Run the image-preparation tool from the repository root. Replace the sample path with the folder containing your original anaglyph images:

```powershell
py tools/prepare_images.py --source "D:\Your\Anaglyphs" --overwrite
```

This scans JPG, PNG, WebP, TIFF and BMP images recursively, leaves originals unchanged, creates 720×540 maximum WebP thumbnails in `r2-upload\thumbnails`, and writes a CSV row for every readable image. The CSV records future R2 object keys in `thumbnail_key` and `original_key`.

The `--overwrite` option replaces the sample metadata CSV. Do not use it after you have started entering captions unless you have backed up your filled-in CSV.

## D. Fill in the metadata

Open `metadata-template.csv` in Excel or LibreOffice. Fill in:
- `date`: exact, approximate (e.g. `Circa 1910`), range, or `Unknown`;
- `location`: transcribe the slide's wording, then use a modern place name if you can identify it;
- `latitude` and `longitude`: coordinates only when sufficiently confident;
- `location_precision`: `exact`, `approximate`, `region`, or `unknown`;
- `inscription`: the original wording, preserving spelling;
- `description`: a short explanation of the scene;
- `keywords`: semicolon-separated themes, for example `Architecture;Tramway;Street scene`.

Do not fill uncertain coordinates just to make every photograph appear on the map. A place name without coordinates is still searchable. Do not change `thumbnail_key` or `original_key`; they match the upload paths.

## E. Upload originals and thumbnails

Run from the repository root (replace the account ID):

```powershell
.\tools\upload_to_r2.ps1 -OriginalsDirectory "D:\Your\Anaglyphs" -ThumbnailsDirectory ".\r2-upload\thumbnails" -BucketName "stereo-photo-archive" -AccountId "YOUR_CLOUDFLARE_ACCOUNT_ID"
```

If PowerShell blocks the script, run it for this session using:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\upload_to_r2.ps1 -OriginalsDirectory "D:\Your\Anaglyphs" -ThumbnailsDirectory ".\r2-upload\thumbnails" -BucketName "stereo-photo-archive" -AccountId "YOUR_CLOUDFLARE_ACCOUNT_ID"
```

Enter the Access Key ID and Secret Access Key when prompted. The script uploads into `originals/<relative path>` and `thumbnails/<relative path>.webp`. It copies files without deleting anything from R2.

## F. Configure browser access (CORS)

Configure CORS after the first object has been uploaded (Cloudflare's CORS setup requires a bucket with at least one object). The website uses browser `fetch()` to download full-resolution files from R2; this cross-origin request requires CORS.

1. Open the bucket's **Settings → CORS Policy**.
2. Select the JSON editor.
3. Copy the contents of the repository's `r2-cors.json` and save the policy.

The policy permits GET/HEAD from:
- `https://virgile-colrat.github.io`
- `http://localhost:8000`
- `http://127.0.0.1:8000`

If the website later moves to a custom domain, add that exact origin to `AllowedOrigins`. The R2 endpoint itself is already configured as the default in `tools/csv_to_json.py`; to change it, pass `--asset-base-url "https://your-assets-domain"` or set `PUBLIC_ASSET_BASE_URL`.

## G. Generate the website catalogue

The converter already knows your current public R2 URL. Generate the website JSON with:

```powershell
py tools/csv_to_json.py
```

This creates `data/photos.json`, with public thumbnail and original URLs. Preview locally with `py -m http.server 8000` and open [http://localhost:8000](http://localhost:8000). Check several images, map pins and the download button. If images display but downloads fail, re-check the R2 CORS policy.

## H. Publish updates to GitHub

Commit these files to the repository:
- the completed `metadata-template.csv`;
- regenerated `data/photos.json`.

Do not commit full-resolution originals, the `r2-upload` staging folder, R2 keys, or credentials. Once committed, the GitHub Pages workflow automatically publishes the updated catalogue.

## Storage and cost

Cloudflare's Standard R2 free allowance currently includes 10 GB-month storage, 1 million Class A operations and 10 million Class B operations per month, with no egress fees. Usage above free allowances is billable. Check the [current R2 pricing](https://developers.cloudflare.com/r2/pricing/) before publishing or inviting lots of visitors.

A bucket's root URL does not provide a directory listing. The website catalogue contains the object URLs, so visitors navigate through the archive rather than browsing the bucket listing.
