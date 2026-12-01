
$ErrorActionPreference = "Stop"

# Move to project root
$ProjectRoot = Split-Path $PSScriptRoot -Parent
Set-Location $ProjectRoot

Write-Host "`n==================================" -ForegroundColor Cyan
Write-Host " GENERICFINDER - DAILY PRECHECK" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan

function Run-Step {
    param([string]$Name, [scriptblock]$Command)

    Write-Host "`n[RUN] $Name" -ForegroundColor Yellow
    & $Command

    if ($LASTEXITCODE -ne 0) {
        throw "FAILED: $Name"
    }

    Write-Host "[PASS] $Name" -ForegroundColor Green
}

# 1. Check Docker
Run-Step "Check Docker" {
    docker info --format '{{.ServerVersion}}'
}

# 2. Start required infrastructure
Run-Step "Start Docker Compose" {
    docker compose up -d
}

# 3. Apply database migrations
Run-Step "Database migrations" {
    uv run alembic upgrade head
}

# 4. Code quality
Run-Step "Ruff checks" {
    uv run ruff check .
}

# 5. Run project tests
Run-Step "Project test suite" {
    uv run poe test
}

# 6. Show Git status
Write-Host "`n[INFO] Git status" -ForegroundColor Cyan
git status --short

Write-Host "`n==================================" -ForegroundColor Green
Write-Host " ALL PRECHECKS COMPLETED" -ForegroundColor Green
Write-Host " READY FOR NEW DEVELOPMENT TASK" -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Green
