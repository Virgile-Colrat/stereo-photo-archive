# Publish the archive with GitHub Pages

This project is a plain static website (HTML, CSS and JavaScript). GitHub Pages can publish it directly from the repository root; no build step or workflow file is needed.

## One-time Pages setting

1. Open [Repository Pages settings](https://github.com/Virgile-Colrat/stereo-photo-archive/settings/pages).
2. Under **Build and deployment → Source**, select **Deploy from a branch**.
3. Under **Branch**, select `main` and `/ (root)`.
4. Click **Save**.

The repository includes `.nojekyll`, so GitHub Pages serves the static files directly without Jekyll processing.

## Check deployment

1. Open the repository's **Actions** tab.
2. Select **Pages build and deployment**.
3. Wait until the latest run completes successfully.
4. The site address is:

   https://virgile-colrat.github.io/stereo-photo-archive/

Every commit pushed to `main` automatically triggers a new deployment.
