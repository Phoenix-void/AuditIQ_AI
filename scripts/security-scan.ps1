# Security scanning script for AuditIQ
# Runs dependency auditing and secret scanning locally

Write-Host "=== AuditIQ Security Scan ===" -ForegroundColor Cyan

# Check if we're in the right directory
if (-not (Test-Path "apps/backend") -or -not (Test-Path "apps/frontend")) {
    Write-Host "Error: Run this script from the project root directory" -ForegroundColor Red
    exit 1
}

# Backend dependency audit
Write-Host "`n[1/4] Backend dependency audit (pip-audit)..." -ForegroundColor Yellow
try {
    & python -m pip install pip-audit
    & python -m pip-audit --requirement apps/backend/requirements.txt --desc
} catch {
    Write-Host "Warning: pip-audit failed or not available" -ForegroundColor Yellow
}

# Frontend dependency audit
Write-Host "`n[2/4] Frontend dependency audit (npm audit)..." -ForegroundColor Yellow
try {
    Push-Location apps/frontend
    & npm audit --audit-level=high
    Pop-Location
} catch {
    Write-Host "Warning: npm audit failed" -ForegroundColor Yellow
}

# Secret scanning with gitleaks
Write-Host "`n[3/4] Secret scanning (gitleaks)..." -ForegroundColor Yellow
try {
    & gitleaks detect --source . --redact --no-banner
    if ($LASTEXITCODE -eq 0) {
        Write-Host "No secrets detected" -ForegroundColor Green
    } else {
        Write-Host "Potential secrets found! Review output above" -ForegroundColor Red
    }
} catch {
    Write-Host "Warning: gitleaks not installed. Install from https://github.com/gitleaks/gitleaks" -ForegroundColor Yellow
}

# Python security linting with bandit
Write-Host "`n[4/4] Python security linting (bandit)..." -ForegroundColor Yellow
try {
    & python -m pip install bandit
    & python -m bandit -r apps/backend/app -ll
} catch {
    Write-Host "Warning: bandit failed or not available" -ForegroundColor Yellow
}

Write-Host "`n=== Security scan complete ===" -ForegroundColor Cyan
