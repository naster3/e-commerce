param(
    [Parameter(Position = 0)]
    [string]$Command = "help",

    [Parameter(Position = 1)]
    [string]$Service = ""
)

function Write-Success {
    param([string]$Message)
    Write-Host "[OK] " -ForegroundColor Green -NoNewline
    Write-Host $Message
}

function Write-ErrorMessage {
    param([string]$Message)
    Write-Host "[ERROR] " -ForegroundColor Red -NoNewline
    Write-Host $Message
}

function Write-Info {
    param([string]$Message)
    Write-Host "[INFO] " -ForegroundColor Cyan -NoNewline
    Write-Host $Message
}

function Write-WarningMessage {
    param([string]$Message)
    Write-Host "[WARN] " -ForegroundColor Yellow -NoNewline
    Write-Host $Message
}

function Write-Header {
    Write-Host ""
    Write-Host "====================================================" -ForegroundColor Blue
    Write-Host "Sanity Catalog Service - Docker helper" -ForegroundColor Blue
    Write-Host "====================================================" -ForegroundColor Blue
    Write-Host ""
}

function Invoke-Compose {
    param(
        [Parameter(Mandatory = $true)]
        [string[]]$Args
    )

    & docker compose @Args
    if ($LASTEXITCODE -ne 0) {
        & docker-compose @Args
    }
    return $LASTEXITCODE
}

function Test-DockerTools {
    try {
        $null = docker --version 2>&1
        $null = docker compose version 2>&1
        Write-Success "Docker y docker compose estan disponibles"
        return $true
    } catch {
        Write-ErrorMessage "Docker o docker compose no estan disponibles"
        return $false
    }
}

function Test-EnvFile {
    if (Test-Path ".env") {
        Write-Success "Archivo .env encontrado"
        return $true
    }

    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env" -Force
        Write-WarningMessage "Se creo .env desde .env.example. Revisa SANITY_PROJECT_ID y SANITY_TOKEN antes de arrancar."
        return $true
    }

    Write-ErrorMessage "No existe .env ni .env.example"
    return $false
}

function Ensure-Directories {
    if (-not (Test-Path "logs")) {
        New-Item -ItemType Directory -Path "logs" -Force | Out-Null
    }
    Write-Success "Directorios locales listos"
}

function Build-Images {
    Write-Info "Construyendo imagenes"
    Invoke-Compose -Args @("build", "--no-cache")
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMessage "Fallo la construccion de imagenes"
        exit 1
    }
    Write-Success "Imagenes construidas"
}

function Start-Services {
    Write-Info "Iniciando servicios"
    Invoke-Compose -Args @("up", "-d")
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMessage "No se pudieron iniciar los servicios"
        exit 1
    }

    Start-Sleep -Seconds 4
    Write-Success "Servicios iniciados"
    Write-Info "Catalog API: http://localhost:5001"
    Write-Info "Health: http://localhost:5001/health"
    Write-Info "Products: http://localhost:5001/api/products"
    Write-Info "Docs: http://localhost:5001/docs"
}

function Stop-Services {
    Write-Info "Deteniendo servicios"
    Invoke-Compose -Args @("down")
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMessage "Fallo al detener servicios"
        exit 1
    }
    Write-Success "Servicios detenidos"
}

function Restart-Services {
    Stop-Services
    Start-Sleep -Seconds 2
    Start-Services
}

function Show-Logs {
    if ([string]::IsNullOrWhiteSpace($Service)) {
        Invoke-Compose -Args @("logs", "-f")
        return
    }
    Invoke-Compose -Args @("logs", "-f", $Service)
}

function Show-Status {
    Write-Info "Estado de contenedores"
    Invoke-Compose -Args @("ps")
    Write-Host ""
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:5001/health" -UseBasicParsing -TimeoutSec 3 -ErrorAction Stop
        if ($response.StatusCode -eq 200) {
            Write-Success "Health check del catalogo OK"
        }
    } catch {
        Write-ErrorMessage "Health check del catalogo fallo"
    }
}

function Clean-All {
    Write-WarningMessage "Esto eliminara contenedores y volumenes del compose local"
    $confirmation = Read-Host "Confirma con y para continuar"
    if ($confirmation -ne "y" -and $confirmation -ne "Y") {
        Write-Info "Operacion cancelada"
        return
    }

    Invoke-Compose -Args @("down", "-v")
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMessage "Fallo la limpieza"
        exit 1
    }

    Write-Success "Limpieza completada"
}

function Run-Tests {
    Write-Info "Ejecutando tests del servicio"
    Invoke-Compose -Args @("exec", "catalog-api", "pytest", "tests", "-v")
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMessage "Los tests fallaron"
        exit 1
    }
    Write-Success "Tests ejecutados correctamente"
}

function Show-Help {
    Write-Info "Uso: .\\docker-deploy.ps1 comando [servicio]"
    Write-Host ""
    Write-Host "Comandos:"
    Write-Host "  build    Construye imagenes"
    Write-Host "  start    Inicia servicios"
    Write-Host "  stop     Detiene servicios"
    Write-Host "  restart  Reinicia servicios"
    Write-Host "  logs     Muestra logs (opcional: logs catalog-api)"
    Write-Host "  status   Muestra estado y health"
    Write-Host "  clean    Elimina contenedores y volumenes"
    Write-Host "  test     Ejecuta tests dentro del contenedor"
    Write-Host ""
}

Write-Header

switch ($Command.ToLower()) {
    "build" {
        if (-not (Test-DockerTools)) { exit 1 }
        if (-not (Test-EnvFile)) { exit 1 }
        Ensure-Directories
        Build-Images
    }
    "start" {
        if (-not (Test-DockerTools)) { exit 1 }
        if (-not (Test-EnvFile)) { exit 1 }
        Ensure-Directories
        Start-Services
    }
    "stop" {
        Stop-Services
    }
    "restart" {
        if (-not (Test-DockerTools)) { exit 1 }
        Restart-Services
    }
    "logs" {
        Show-Logs
    }
    "status" {
        Show-Status
    }
    "clean" {
        Clean-All
    }
    "test" {
        if (-not (Test-DockerTools)) { exit 1 }
        Run-Tests
    }
    default {
        Show-Help
    }
}

Write-Host ""
