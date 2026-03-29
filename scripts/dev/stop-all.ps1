$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Resolve-Path (Join-Path $scriptDir "..\..")
$pidFile = Join-Path $root ".runtime\run-all.pids.json"

if (-not (Test-Path $pidFile)) {
    Write-Host "No hay archivo de PIDs en $pidFile"
    exit 0
}

$data = Get-Content $pidFile -Raw | ConvertFrom-Json

if (-not $data.services) {
    Remove-Item $pidFile -Force
    Write-Host "Archivo de PIDs vacio, limpiado."
    exit 0
}

foreach ($service in $data.services) {
    $proc = Get-Process -Id $service.pid -ErrorAction SilentlyContinue
    if ($null -ne $proc) {
        try {
            $null = & taskkill.exe /PID $service.pid /T /F 2>$null
            if ($LASTEXITCODE -eq 0) {
                Write-Host ("Detenido {0} (PID {1}) y sus hijos" -f $service.name, $service.pid)
            } else {
                Write-Host ("No se pudo detener {0} (PID {1}), codigo {2}" -f $service.name, $service.pid, $LASTEXITCODE)
            }
        } catch {
            Write-Host ("No se pudo detener {0} (PID {1}): {2}" -f $service.name, $service.pid, $_.Exception.Message)
        }
    } else {
        Write-Host ("{0} (PID {1}) ya no estaba corriendo." -f $service.name, $service.pid)
    }
}

Remove-Item $pidFile -Force
Write-Host "Estado limpiado."
