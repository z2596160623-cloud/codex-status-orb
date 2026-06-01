param(
  [string]$Python = "python",
  [switch]$OneFile
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv")) {
  if (Get-Command py -ErrorAction SilentlyContinue) {
    py -3.11 -m venv .venv
  } else {
    & $Python -m venv .venv
  }
}

.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[build]"

$mode = @("--onedir")
if ($OneFile) {
  $mode = @("--onefile")
}

.\.venv\Scripts\pyinstaller.exe `
  --noconfirm `
  --clean `
  --name CodexStatusOrb `
  --windowed `
  $mode `
  --paths src `
  src\codex_status_orb\__main__.py
