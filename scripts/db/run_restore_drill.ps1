param(
  [string]$Environment = "staging",
  [string]$OutputPath = ".\artifacts\db-drill-report.txt"
)

$ErrorActionPreference = "Stop"

Write-Host "[db-drill] Starting backup/restore drill in environment: $Environment"

if (-not $env:DB_BACKUP_CMD) {
  throw "DB_BACKUP_CMD is required."
}
if (-not $env:DB_RESTORE_CMD) {
  throw "DB_RESTORE_CMD is required."
}

$start = Get-Date

Write-Host "[db-drill] Running backup command..."
Invoke-Expression $env:DB_BACKUP_CMD
$afterBackup = Get-Date

Write-Host "[db-drill] Running restore command..."
Invoke-Expression $env:DB_RESTORE_CMD
$afterRestore = Get-Date

$backupSeconds = ($afterBackup - $start).TotalSeconds
$restoreSeconds = ($afterRestore - $afterBackup).TotalSeconds
$totalSeconds = ($afterRestore - $start).TotalSeconds

$report = @"
Database Drill Report
=====================
Environment: $Environment
Started: $start
Finished: $afterRestore
Backup duration (s): $backupSeconds
Restore duration (s): $restoreSeconds
Total duration (s): $totalSeconds
"@

$reportDir = Split-Path -Path $OutputPath -Parent
if (-not [string]::IsNullOrWhiteSpace($reportDir)) {
  New-Item -ItemType Directory -Force -Path $reportDir | Out-Null
}
$report | Set-Content -Encoding UTF8 -Path $OutputPath

Write-Host "[db-drill] Completed. Report: $OutputPath"

