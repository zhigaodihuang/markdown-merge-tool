param(
    [string]$Python = "py",
    [string]$OutputName = "MarkdownMergeTool"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$ReleaseDir = Join-Path $Root "dist\$OutputName"

& $Python -3 -m pip install --upgrade pip
& $Python -3 -m pip install -r requirements.txt pyinstaller

& $Python -3 -m PyInstaller `
    --noconfirm `
    --clean `
    --windowed `
    --onefile `
    --distpath $ReleaseDir `
    --name $OutputName `
    run_gui.py

New-Item -ItemType Directory -Force -Path $ReleaseDir | Out-Null
Copy-Item -Force ".\run_gui.bat" (Join-Path $ReleaseDir "run_gui.bat")
Copy-Item -Force ".\README.md" (Join-Path $ReleaseDir "README.txt")
Copy-Item -Force ".\LICENSE.txt" (Join-Path $ReleaseDir "LICENSE.txt")
Copy-Item -Force ".\version.txt" (Join-Path $ReleaseDir "version.txt")
Copy-Item -Force ".\CHANGELOG.txt" (Join-Path $ReleaseDir "CHANGELOG.txt")

Write-Host "Build complete. Output folder is .\dist\$OutputName"
