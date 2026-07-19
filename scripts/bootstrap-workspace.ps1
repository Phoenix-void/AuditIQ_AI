$ErrorActionPreference = "Stop"

$requiredDirs = @(
  "apps/frontend",
  "apps/backend",
  "packages/shared",
  "docs/adr",
  "deployment",
  ".agents/prompts"
)

foreach ($dir in $requiredDirs) {
  if (-not (Test-Path -Path $dir)) {
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    Write-Host "Created $dir"
  } else {
    Write-Host "Exists  $dir"
  }
}
