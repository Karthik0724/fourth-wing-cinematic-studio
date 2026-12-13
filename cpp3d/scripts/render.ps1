param(
  [string]$BuildConfig = "Release",
  [string]$Output = "out/staircase-proof.mp4"
)
$ErrorActionPreference = "Stop"
$exe = Join-Path $PSScriptRoot "build/$BuildConfig/staircase_proof.exe"
if (!(Test-Path $exe)) { throw "Executable not found. Run .\\scripts\\check-and-build.ps1 first." }
if (!(Get-Command ffmpeg -ErrorAction SilentlyContinue)) { throw "ffmpeg.exe is not on PATH." }
New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot "frames") | Out-Null
New-Item -ItemType Directory -Force -Path (Split-Path (Join-Path $PSScriptRoot $Output)) | Out-Null
& $exe (Join-Path $PSScriptRoot "frames")
if ($LASTEXITCODE -ne 0) { throw "C++ frame renderer failed with exit code $LASTEXITCODE" }
$pattern = Join-Path $PSScriptRoot "frames/frame_%04d.png"
$dest = Join-Path $PSScriptRoot $Output
ffmpeg -y -framerate 24 -i $pattern -c:v libx264 -pix_fmt yuv420p -crf 18 -preset medium -movflags +faststart $dest
if ($LASTEXITCODE -ne 0) { throw "FFmpeg encoding failed." }
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration -of default=noprint_wrappers=1 $dest
Write-Host "Created $dest"
