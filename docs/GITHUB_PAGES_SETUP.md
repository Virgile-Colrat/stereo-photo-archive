# Publish the archive with GitHub Pages

The repository includes an Actions workflow at `.github/workflows/deploy.yml`. It validates the catalogue JSON and deploys the static site whenever a commit is pushed to `main`.

## One-time Pages setting

1. Open [Repository Pages settings](https://github.com/Virgile-Colrat/stereo-photo-archive/settings/pages).
2. Under **Build and deployment → Source**, select **GitHub Actions**.
3. Save if GitHub shows a save button.

Do not choose **Deploy from a branch** while using this workflow.

## Check deployment

1. Open the repository's **Actions** tab.
2. Select **Deploy static archive to GitHub Pages**.
3. Wait for the first run to complete successfully.
4. The site should be available at:

   https://virgile-colrat.github.io/stereo-photo-archive/

If the workflow fails, open the run and inspect the failed step. The workflow currently validates `data/photos.json` before publishing.

Every subsequent commit to `main` triggers a new deployment automatically.
