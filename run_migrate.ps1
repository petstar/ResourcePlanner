$ErrorActionPreference = "Continue"
Write-Host "Starting migration..."
python backend/quick_migrate.py
if ($LASTEXITCODE -eq 0) {
    Write-Host "Migration script completed with exit code: $LASTEXITCODE"
} else {
    Write-Host "Migration script failed with exit code: $LASTEXITCODE"
}
Read-Host "Press Enter to continue"