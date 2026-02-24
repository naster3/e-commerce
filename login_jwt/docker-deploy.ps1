# ==============================================================
# 🐳 Script de deployment para Docker (Windows PowerShell)
# Uso: .\docker-deploy.ps1 [build|start|stop|restart|logs|status|clean|backup|restore]
# ==============================================================

param(
    [Parameter(Position=0)]
    [string]$Command = 'help',
    
    [Parameter(Position=1)]
    [string]$Arg1 = ''
)

# ==============================================================
# Funciones helper
# ==============================================================

function Print-Success {
    param([string]$Message)
    Write-Host ("[OK] " + $Message) -ForegroundColor Green
}

function Print-Error {
    param([string]$Message)
    Write-Host ("[ERROR] " + $Message) -ForegroundColor Red
}

function Print-Info {
    param([string]$Message)
    Write-Host ("[INFO] " + $Message) -ForegroundColor Cyan
}

function Print-Warning {
    param([string]$Message)
    Write-Host ("[WARN] " + $Message) -ForegroundColor Yellow
}

function Print-Header {
    Write-Host ''
    Write-Host '╔════════════════════════════════════════════════════════╗' -ForegroundColor Blue
    Write-Host '║     Auth Microservice - Docker Deployment Script        ║' -ForegroundColor Blue
    Write-Host '╚════════════════════════════════════════════════════════╝' -ForegroundColor Blue
    Write-Host ''
}

# ==============================================================
# Verificaciones iniciales
# ==============================================================

function Check-Docker {
    try {
        docker --version | Out-Null
        docker-compose --version | Out-Null
        Print-Success "Docker y Docker Compose están instalados"
        return $true
    } catch {
        Print-Error "Docker o Docker Compose no están instalados"
        Print-Info "Descarga Docker Desktop: https://www.docker.com/products/docker-desktop"
        return $false
    }
}

function Check-Env {
    if (-not (Test-Path ".env.docker")) {
        Print-Warning "Archivo .env.docker no encontrado"
        return $false
    }

    Copy-Item ".env.docker" ".env" -Force
    Print-Success "Variables de entorno configuradas"
    return $true
}

function Create-Directories {
    Print-Info "Creando directorios necesarios..."
    $dirs = @("logs", "logs\nginx", "nginx", "nginx\ssl")
    foreach ($dir in $dirs) {
        if (-not (Test-Path $dir)) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
        }
    }
    Print-Success "Directorios creados correctamente"
}

# ==============================================================
# Acciones principales
# ==============================================================

function Build-Images {
    Print-Info 'Construyendo imágenes Docker...'
    docker-compose build --no-cache
    if ($LASTEXITCODE -eq 0) {
        Print-Success 'Imágenes construidas exitosamente'
    } else {
        Print-Error 'Error construyendo imágenes'
        exit 1
    }
}

function Start-Services {
    Print-Info 'Iniciando servicios...'
    docker-compose up -d

    if ($LASTEXITCODE -eq 0) {
        Print-Info 'Esperando que los servicios estén listos...'
        Start-Sleep -Seconds 10
        Print-Success 'Servicios iniciados correctamente'
        Print-Info 'Auth Service: http://localhost:5000'
        Print-Info 'Nginx Proxy:  http://localhost'
        Print-Info 'PostgreSQL:   localhost:5432'
    } else {
        Print-Error 'Error iniciando servicios'
        docker-compose ps
        exit 1
    }
}

function Stop-Services {
    Print-Info 'Deteniendo servicios...'
    docker-compose down
    if ($LASTEXITCODE -eq 0) {
        Print-Success 'Servicios detenidos correctamente'
    } else {
        Print-Error 'Error deteniendo servicios'
    }
}

function Restart-Services {
    Print-Info 'Reiniciando servicios...'
    Stop-Services
    Start-Sleep -Seconds 2
    Start-Services
}

function Show-Logs {
    param([string]$Service = '')
    if ($Service -eq '') {
        docker-compose logs -f
    } else {
        docker-compose logs -f $Service
    }
}

function Show-Status {
    Print-Info 'Estado de los servicios:'
    docker-compose ps
    Write-Host ''
    Print-Info 'Verificando health checks...'

    # Auth Service
    try {
        $response = Invoke-WebRequest -Uri 'http://localhost:5000/health' -UseBasicParsing -TimeoutSec 3
        if ($response.StatusCode -eq 200) { Print-Success 'Auth Service: Healthy' }
    } catch { Print-Error 'Auth Service: Unhealthy' }

    # Nginx
    try {
        $response = Invoke-WebRequest -Uri 'http://localhost/health' -UseBasicParsing -TimeoutSec 3
        if ($response.StatusCode -eq 200) { Print-Success 'Nginx Proxy: Healthy' }
    } catch { Print-Error 'Nginx Proxy: Unhealthy' }
}

function Clean-All {
    Print-Warning 'Esto eliminará todos los contenedores, volúmenes y datos.'
    $confirmation = Read-Host '¿Estás seguro? (y/N)'
    if ($confirmation -eq 'y' -or $confirmation -eq 'Y') {
        Print-Info 'Limpiando...'
        docker-compose down -v
        docker system prune -f
        Print-Success 'Limpieza completada'
    } else {
        Print-Info 'Operación cancelada'
    }
}

function Backup-Database {
    Print-Info 'Creando backup de la base de datos...'
    $timestamp = Get-Date -Format 'yyyyMMdd_HHmmss'
    $backupFile = "backup_$timestamp.sql"

    docker-compose exec -T db pg_dump -U auth_user auth_db | Out-File -FilePath $backupFile -Encoding UTF8

    if (Test-Path $backupFile) {
        Print-Success "Backup creado: $backupFile"
    } else {
        Print-Error 'Error creando backup'
        exit 1
    }
}

function Restore-Database {
    param([string]$BackupFile)
    if ($BackupFile -eq '') {
        Print-Error 'Especifica el archivo de backup'
        Print-Info 'Uso: .\docker-deploy.ps1 restore archivo.sql'
        exit 1
    }
    if (-not (Test-Path $BackupFile)) {
        Print-Error "Archivo no encontrado: $BackupFile"
        exit 1
    }
    Print-Warning 'Esto sobrescribirá la base de datos actual'
    $confirmation = Read-Host '¿Continuar? (y/N)'
    if ($confirmation -eq 'y' -or $confirmation -eq 'Y') {
        Print-Info 'Restaurando backup...'
        Get-Content $BackupFile | docker-compose exec -T db psql -U auth_user auth_db
        Print-Success 'Backup restaurado correctamente'
    } else {
        Print-Info 'Operación cancelada'
    }
}

# ==============================================================
# Ejecución principal
# ==============================================================

Print-Header

if (-not (Check-Docker)) { exit 1 }
if (-not (Check-Env)) {
    Print-Error 'Configura el archivo .env.docker primero'
    exit 1
}

Create-Directories

switch ($Command.ToLower()) {
    'build'   { Build-Images }
    'start'   { Start-Services }
    'stop'    { Stop-Services }
    'restart' { Restart-Services }
    'logs'    { Show-Logs -Service $Arg1 }
    'status'  { Show-Status }
    'clean'   { Clean-All }
    'backup'  { Backup-Database }
    'restore' { Restore-Database -BackupFile $Arg1 }
    default {
        Print-Info 'Uso: .\docker-deploy.ps1 comando'
        Write-Host ''
        Write-Host 'Comandos disponibles:' -ForegroundColor Yellow
        Write-Host '  build   - Construir las imágenes Docker'
        Write-Host '  start   - Iniciar todos los servicios'
        Write-Host '  stop    - Detener todos los servicios'
        Write-Host '  restart - Reiniciar todos los servicios'
        Write-Host '  logs    - Ver logs en tiempo real'
        Write-Host '  status  - Ver estado de los servicios'
        Write-Host '  clean   - Limpiar todo (incluye volúmenes)'
        Write-Host '  backup  - Crear backup de la base de datos'
        Write-Host '  restore - Restaurar backup desde archivo'
        Write-Host ''
        Write-Host 'Ejemplos:' -ForegroundColor Cyan
        Write-Host '  .\docker-deploy.ps1 build'
        Write-Host '  .\docker-deploy.ps1 start'
        Write-Host '  .\docker-deploy.ps1 logs auth-service'
        Write-Host '  .\docker-deploy.ps1 restore backup.sql'
    }
}

Write-Host ''
