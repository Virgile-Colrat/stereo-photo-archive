param(
    [Parameter(Mandatory=$true)][string]$OriginalsDirectory,
    [Parameter(Mandatory=$true)][string]$ThumbnailsDirectory,
    [Parameter(Mandatory=$true)][string]$BucketName,
    [Parameter(Mandatory=$true)][string]$AccountId
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command rclone -ErrorAction SilentlyContinue)) {
    throw "rclone is not installed. Install it from https://rclone.org/downloads/ and reopen PowerShell."
}
if (-not (Test-Path -LiteralPath $OriginalsDirectory -PathType Container)) {
    throw "Originals folder not found: $OriginalsDirectory"
}
if (-not (Test-Path -LiteralPath $ThumbnailsDirectory -PathType Container)) {
    throw "Thumbnails folder not found: $ThumbnailsDirectory"
}

Write-Host "Create an R2 API token restricted to this bucket with Object Read & Write permissions."
$accessKey = Read-Host "R2 Access Key ID"
$secureSecret = Read-Host "R2 Secret Access Key" -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureSecret)
try {
    $secret = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
}

# Temporary process-only rclone configuration. Credentials are not written to this repository.
$env:RCLONE_CONFIG_R2_TYPE = "s3"
$env:RCLONE_CONFIG_R2_PROVIDER = "Cloudflare"
$env:RCLONE_CONFIG_R2_ACCESS_KEY_ID = $accessKey
$env:RCLONE_CONFIG_R2_SECRET_ACCESS_KEY = $secret
$env:RCLONE_CONFIG_R2_ENDPOINT = "https://$AccountId.r2.cloudflarestorage.com"
$env:RCLONE_CONFIG_R2_REGION = "auto"
$env:RCLONE_CONFIG_R2_NO_CHECK_BUCKET = "true"

try {
    Write-Host ""
    Write-Host "Uploading originals to $BucketName/originals ..."
    rclone copy $OriginalsDirectory "r2:$BucketName/originals" --progress --transfers 4 --checkers 8
    if ($LASTEXITCODE -ne 0) { throw "Original image upload failed (rclone exit code $LASTEXITCODE)." }

    Write-Host ""
    Write-Host "Uploading thumbnails to $BucketName/thumbnails ..."
    rclone copy $ThumbnailsDirectory "r2:$BucketName/thumbnails" --progress --transfers 4 --checkers 8
    if ($LASTEXITCODE -ne 0) { throw "Thumbnail upload failed (rclone exit code $LASTEXITCODE)." }

    Write-Host ""
    Write-Host "Upload complete. No credentials were saved in the project."
} finally {
    Remove-Item Env:RCLONE_CONFIG_R2_ACCESS_KEY_ID -ErrorAction SilentlyContinue
    Remove-Item Env:RCLONE_CONFIG_R2_SECRET_ACCESS_KEY -ErrorAction SilentlyContinue
    Remove-Item Env:RCLONE_CONFIG_R2_ENDPOINT -ErrorAction SilentlyContinue
    Remove-Item Env:RCLONE_CONFIG_R2_REGION -ErrorAction SilentlyContinue
    Remove-Item Env:RCLONE_CONFIG_R2_NO_CHECK_BUCKET -ErrorAction SilentlyContinue
    Remove-Item Env:RCLONE_CONFIG_R2_TYPE -ErrorAction SilentlyContinue
    Remove-Item Env:RCLONE_CONFIG_R2_PROVIDER -ErrorAction SilentlyContinue
    $secret = $null
    $secureSecret.Dispose()
}
