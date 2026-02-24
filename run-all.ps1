param(
    [switch]$Restart
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$runtimeDir = Join-Path $root ".runtime"
$logsDir = Join-Path $runtimeDir "logs"
$pidFile = Join-Path $runtimeDir "run-all.pids.json"
$psExe = (Get-Command powershell -ErrorAction Stop).Source
$dotenvPath = Join-Path $root ".env"

New-Item -ItemType Directory -Path $logsDir -Force | Out-Null

if ($Restart -and (Test-Path (Join-Path $root "stop-all.ps1"))) {
    & (Join-Path $root "stop-all.ps1")
}

if (Test-Path $pidFile) {
    Write-Error "Ya existe $pidFile. Ejecuta .\stop-all.ps1 o usa .\run-all.ps1 -Restart"
}

if (Test-Path $dotenvPath) {
    Get-Content $dotenvPath | ForEach-Object {
        $line = $_.Trim()
        if ([string]::IsNullOrWhiteSpace($line) -or $line.StartsWith("#")) {
            return
        }

        $equalsIndex = $line.IndexOf("=")
        if ($equalsIndex -lt 1) {
            return
        }

        $key = $line.Substring(0, $equalsIndex).Trim()
        $value = $line.Substring($equalsIndex + 1).Trim()

        if (
            ($value.StartsWith('"') -and $value.EndsWith('"')) -or
            ($value.StartsWith("'") -and $value.EndsWith("'"))
        ) {
            $value = $value.Substring(1, $value.Length - 2)
        }

        [System.Environment]::SetEnvironmentVariable($key, $value, "Process")
    }
}

# Keep JWT validation consistent across auth/cart/orders/payments in local dev.
$jwtSecretKey = [System.Environment]::GetEnvironmentVariable("JWT_SECRET_KEY", "Process")
if ([string]::IsNullOrWhiteSpace($jwtSecretKey)) {
    $jwtSecretKey = "dev-monolith-jwt-secret-change-this"
    [System.Environment]::SetEnvironmentVariable("JWT_SECRET_KEY", $jwtSecretKey, "Process")
}

$jwtSecret = [System.Environment]::GetEnvironmentVariable("JWT_SECRET", "Process")
if ([string]::IsNullOrWhiteSpace($jwtSecret)) {
    [System.Environment]::SetEnvironmentVariable("JWT_SECRET", $jwtSecretKey, "Process")
}

$jwtAlgorithm = [System.Environment]::GetEnvironmentVariable("JWT_ALGORITHM", "Process")
if ([string]::IsNullOrWhiteSpace($jwtAlgorithm)) {
    [System.Environment]::SetEnvironmentVariable("JWT_ALGORITHM", "HS256", "Process")
}

# Keep payment -> notification webhook integration enabled in local dev.
$notificationWebhookKey = [System.Environment]::GetEnvironmentVariable("NOTIFICATION_WEBHOOK_API_KEY", "Process")
if ([string]::IsNullOrWhiteSpace($notificationWebhookKey)) {
    $notificationWebhookKey = "dev-monolith-webhook-key"
    [System.Environment]::SetEnvironmentVariable("NOTIFICATION_WEBHOOK_API_KEY", $notificationWebhookKey, "Process")
}

$allowedWebhookKeys = [System.Environment]::GetEnvironmentVariable("ALLOWED_WEBHOOK_KEYS", "Process")
if ([string]::IsNullOrWhiteSpace($allowedWebhookKeys)) {
    [System.Environment]::SetEnvironmentVariable(
        "ALLOWED_WEBHOOK_KEYS",
        "payments:$notificationWebhookKey",
        "Process"
    )
}

$monolithThreaded = [System.Environment]::GetEnvironmentVariable("MONOLITH_THREADED", "Process")
if ([string]::IsNullOrWhiteSpace($monolithThreaded)) {
    [System.Environment]::SetEnvironmentVariable("MONOLITH_THREADED", "true", "Process")
}

function Start-ServiceProcess {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$WorkingDirectory,
        [Parameter(Mandatory = $true)][string]$Command
    )

    $stdoutPath = Join-Path $logsDir "$Name.out.log"
    $stderrPath = Join-Path $logsDir "$Name.err.log"

    $psCommand = "Set-Location '$WorkingDirectory'; $Command"

    $process = Start-Process `
        -FilePath $psExe `
        -ArgumentList @("-NoLogo", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", $psCommand) `
        -WorkingDirectory $root `
        -RedirectStandardOutput $stdoutPath `
        -RedirectStandardError $stderrPath `
        -PassThru

    [PSCustomObject]@{
        name = $Name
        pid = $process.Id
        command = $Command
        cwd = $WorkingDirectory
        stdout = $stdoutPath
        stderr = $stderrPath
    }
}

$services = @()

$services += Start-ServiceProcess `
    -Name "frontend" `
    -WorkingDirectory (Join-Path $root "web") `
    -Command "pnpm dev"

$services += Start-ServiceProcess `
    -Name "sanity" `
    -WorkingDirectory (Join-Path $root "sanity") `
    -Command "pnpm dev"

$services += Start-ServiceProcess `
    -Name "monolith" `
    -WorkingDirectory $root `
    -Command "`$env:MONOLITH_DEBUG='false'; if (Test-Path '.\.venv\Scripts\python.exe') { .\.venv\Scripts\python.exe monolith\run.py } else { python monolith\run.py }"

$payload = [PSCustomObject]@{
    startedAt = (Get-Date).ToString("o")
    services = $services
}

$payload | ConvertTo-Json -Depth 5 | Set-Content -Path $pidFile -Encoding UTF8

Write-Host ""
Write-Host "Servicios iniciados:"
foreach ($service in $services) {
    Write-Host ("- {0} (PID {1})" -f $service.name, $service.pid)
    Write-Host ("  logs: {0} | {1}" -f $service.stdout, $service.stderr)
}

Write-Host ""
Write-Host "URLs esperadas:"
Write-Host "- Frontend:  http://localhost:5173"
Write-Host "- Sanity:    http://localhost:3333"
Write-Host "- Monolith:  http://localhost:5000"
Write-Host ""
Write-Host "Para detener todo: .\stop-all.ps1"
