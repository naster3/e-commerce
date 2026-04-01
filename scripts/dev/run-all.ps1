param(
    [switch]$Restart
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Resolve-Path (Join-Path $scriptDir "..\..")
$runtimeDir = Join-Path $root ".runtime"
$logsDir = Join-Path $runtimeDir "logs"
$pidFile = Join-Path $runtimeDir "run-all.pids.json"
$psExe = (Get-Command powershell -ErrorAction Stop).Source
$dotenvPath = Join-Path $root ".env"
$stopScript = Join-Path $scriptDir "stop-all.ps1"

New-Item -ItemType Directory -Path $logsDir -Force | Out-Null

if (Test-Path $pidFile) {
    Write-Host "Se detecto una ejecucion previa del stack. Reiniciando..."
    if (Test-Path $stopScript) {
        & $stopScript
    } else {
        Remove-Item $pidFile -Force
    }
} elseif ($Restart -and (Test-Path $stopScript)) {
    & $stopScript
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

# Normalize duplicated Path/PATH entries in the current PowerShell process.
$pathValue = [System.Environment]::GetEnvironmentVariable("Path", "Process")
if (-not [string]::IsNullOrWhiteSpace($pathValue)) {
    [System.Environment]::SetEnvironmentVariable("Path", $pathValue, "Process")
}
try {
    Remove-Item Env:PATH -ErrorAction Stop
} catch {
    # Ignore if the provider cannot remove it or if it does not exist.
}
if (-not [string]::IsNullOrWhiteSpace($pathValue)) {
    [System.Environment]::SetEnvironmentVariable("Path", $pathValue, "Process")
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

$secretKey = [System.Environment]::GetEnvironmentVariable("SECRET_KEY", "Process")
if ([string]::IsNullOrWhiteSpace($secretKey)) {
    [System.Environment]::SetEnvironmentVariable("SECRET_KEY", $jwtSecretKey, "Process")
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

$supervisorPath = Join-Path $root "scripts\dev\dev_stack_supervisor.py"
$supervisorStdout = Join-Path $logsDir "monolith.out.log"
$supervisorStderr = Join-Path $logsDir "monolith.err.log"

$pythonExe = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $pythonExe)) {
    $pythonExe = "python"
}

$supervisor = Start-Process `
    -FilePath $pythonExe `
    -ArgumentList @($supervisorPath) `
    -WorkingDirectory $root `
    -RedirectStandardOutput $supervisorStdout `
    -RedirectStandardError $supervisorStderr `
    -PassThru

$waitUntil = (Get-Date).AddSeconds(30)
while ((Get-Date) -lt $waitUntil -and -not (Test-Path $pidFile)) {
    if ($supervisor.HasExited) {
        break
    }
    Start-Sleep -Milliseconds 250
}

if (-not (Test-Path $pidFile)) {
    $diagnostic = "El supervisor no genero $pidFile dentro del tiempo esperado. Revisa $supervisorStderr"
    if ($supervisor.HasExited) {
        $diagnostic = "$diagnostic. El proceso termino con codigo $($supervisor.ExitCode)."
    }
    Write-Error $diagnostic
}

$payload = Get-Content $pidFile -Raw | ConvertFrom-Json
$services = @($payload.services)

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
Write-Host "- Gateway:   http://localhost:5000"
Write-Host ""
Write-Host "Para detener todo: .\scripts\dev\stop-all.ps1"
