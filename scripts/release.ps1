param(
  [string]$Version = "0.1.0"
)

$ErrorActionPreference = "Stop"

Write-Host "Building Codex Status Orb $Version"
.\scripts\build.ps1

Write-Host "Run these checks before publishing:"
Write-Host "  1. Start dist\\CodexStatusOrb\\CodexStatusOrb.exe"
Write-Host "  2. Verify tray, settings, right-click menu, and Codex lifecycle"
Write-Host "  3. Create GitHub release using docs\\release.md"
