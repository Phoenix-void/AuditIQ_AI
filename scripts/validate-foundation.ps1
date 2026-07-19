$ErrorActionPreference = "Stop"

$requiredPaths = @(
  "README.md",
  ".gitignore",
  ".editorconfig",
  ".env.example",
  "CONTRIBUTING.md",
  "apps/frontend/.env.example",
  "apps/backend/.env.example",
  ".agents/prompts/frontend.md",
  ".agents/prompts/backend.md",
  ".agents/prompts/database.md",
  ".agents/prompts/testing.md",
  ".agents/prompts/deployment.md",
  ".agents/prompts/ui.md",
  ".agents/prompts/security.md",
  ".agents/prompts/ai.md",
  "docs/adr/001-fastapi-api-gateway.md",
  "docs/adr/002-zustand-global-state.md",
  "docs/adr/003-tailwind-shadcn-design-system.md"
)

$missing = @()
foreach ($path in $requiredPaths) {
  if (-not (Test-Path -Path $path)) {
    $missing += $path
  }
}

if ($missing.Count -gt 0) {
  Write-Error ("Missing required foundation paths:`n" + ($missing -join "`n"))
}

Write-Host "Foundation validation passed."
