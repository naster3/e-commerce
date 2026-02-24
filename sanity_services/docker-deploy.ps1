param(
    [Parameter(Position=0)]
    [string]$Command = 'help',
    
    [Parameter(Position=1)]
    [string]$Service = ''
)

function Print-Success {
    param([string]$Message)
    Write-Host '[✓] ' -ForegroundColor Green -NoNewline
    Write-Host $Message
}

function Print-Error {
    param([string]$Message)
    Write-Host '[✗] ' -ForegroundColor Red -NoNewline
    Write-Host $Message
}

function Print-Info {
    param([string]$Message)
    Write-Host '[ℹ] ' -ForegroundColor Cyan -NoNewline
    Write-Host $Message
}

function Print-Warning {
    param([string]$Message)
    Write-Host '[⚠] ' -ForegroundColor Yellow -NoNewline
    Write-Host $Message
}

function Print-Header {
    Write-Host ''
    Write-Host '╔══════════════════════════════════════════════════════╗' -ForegroundColor Blue
    Write-Host '║   Flask Sanity CMS - Docker Deployment Script      ║' -ForegroundColor Blue
    Write-Host '╚══════════════════════════════════════════════════════╝' -ForegroundColor Blue
    Write-Host ''
}

function Check-Docker {
    try {
        $null = docker --version 2>&1
        $dockerComposeVersion = docker compose version 2>&1
        if (-not $dockerComposeVersion) {
            $null = docker-compose --version 2>&1
        }
        Print-Success 'Docker y Docker Compose están instalados'
        return $true
    } catch {
        Print-Error 'Docker o Docker Compose no están instalados'
        Print-Info 'Descarga Docker Desktop: https://www.docker.com/products/docker-desktop'
        return $false
    }
}

function Check-Env {
    if (-not (Test-Path '.env')) {
        if (Test-Path '.env.example') {
            Print-Warning 'Archivo .env no encontrado, copiando desde .env.example'
            Copy-Item '.env.example' '.env' -Force
            Print-Warning '⚠️  IMPORTANTE: Edita el archivo .env con tus credenciales antes de continuar'
            Print-Info 'Presiona Enter después de configurar el archivo .env...'
            Read-Host
        } else {
            Print-Error 'Archivo .env no encontrado'
            Print-Info 'Crea un archivo .env con las variables necesarias'
            return $false
        }
    }
    Print-Success 'Variables de entorno configuradas'
    return $true
}

function Create-Directories {
    Print-Info 'Creando directorios necesarios...'
    $dirs = @('logs')
    foreach ($dir in $dirs) {
        if (-not (Test-Path $dir)) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
        }
    }
    Print-Success 'Directorios creados correctamente'
}

function Build-Images {
    Print-Info 'Construyendo imágenes Docker...'
    
    try {
        docker compose build --no-cache 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) {
            docker-compose build --no-cache
        }
    } catch {
        docker-compose build --no-cache
    }
    
    if ($LASTEXITCODE -eq 0) {
        Print-Success 'Imágenes construidas exitosamente'
    } else {
        Print-Error 'Error construyendo imágenes'
        exit 1
    }
}

function Start-Services {
    Print-Info 'Iniciando servicios...'
    
    try {
        docker compose up -d 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) {
            docker-compose up -d
        }
    } catch {
        docker-compose up -d
    }
    
    if ($LASTEXITCODE -eq 0) {
        Print-Info 'Esperando que los servicios estén listos...'
        Start-Sleep -Seconds 5
        
        Print-Success 'Servicios iniciados correctamente'
        Write-Host ''
        Print-Info '🚀 Servicios disponibles:'
        Print-Info '   - Flask API: http://localhost:5001'
        Print-Info '   - Health Check: http://localhost:5001/api/products/health'
        Print-Info '   - Products: http://localhost:5001/api/products'
    } else {
        Print-Error 'Error iniciando servicios'
        Show-Status
        exit 1
    }
}

function Stop-Services {
    Print-Info 'Deteniendo servicios...'
    
    try {
        docker compose down 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) {
            docker-compose down
        }
    } catch {
        docker-compose down
    }
    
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
    param([string]$ServiceName = '')
    
    if ($ServiceName -eq '') {
        try {
            docker compose logs -f 2>&1
            if ($LASTEXITCODE -ne 0) {
                docker-compose logs -f
            }
        } catch {
            docker-compose logs -f
        }
    } else {
        try {
            docker compose logs -f $ServiceName 2>&1
            if ($LASTEXITCODE -ne 0) {
                docker-compose logs -f $ServiceName
            }
        } catch {
            docker-compose logs -f $ServiceName
        }
    }
}

function Show-Status {
    Print-Info 'Estado de los servicios:'
    
    try {
        docker compose ps 2>&1
        if ($LASTEXITCODE -ne 0) {
            docker-compose ps
        }
    } catch {
        docker-compose ps
    }
    
    Write-Host ''
    Print-Info 'Verificando health checks...'
    
    try {
        $response = Invoke-WebRequest -Uri 'http://localhost:5001/api/products/health' -UseBasicParsing -TimeoutSec 3 -ErrorAction Stop
        if ($response.StatusCode -eq 200) {
            Print-Success 'Flask Service: Healthy ✓'
        }
    } catch {
        Print-Error 'Flask Service: Unhealthy ✗'
    }
}

function Clean-All {
    Print-Warning '⚠️  Esto eliminará todos los contenedores, volúmenes y datos.'
    $confirmation = Read-Host '¿Estás seguro? (y/N)'
    
    if ($confirmation -eq 'y' -or $confirmation -eq 'Y') {
        Print-Info 'Limpiando...'
        
        try {
            docker compose down -v 2>&1 | Out-Null
            if ($LASTEXITCODE -ne 0) {
                docker-compose down -v
            }
        } catch {
            docker-compose down -v
        }
        
        docker system prune -f
        Print-Success 'Limpieza completada'
    } else {
        Print-Info 'Operación cancelada'
    }
}

function Deploy-Production {
    Print-Info '🚀 Iniciando deployment a producción...'
    Write-Host ''
    
    if (-not (Check-Docker)) { exit 1 }
    if (-not (Check-Env)) { exit 1 }
    Create-Directories
    
    Print-Info 'Paso 1/4: Construyendo imágenes...'
    Build-Images
    
    Print-Info 'Paso 2/4: Deteniendo servicios antiguos...'
    try {
        docker compose down 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) {
            docker-compose down 2>&1 | Out-Null
        }
    } catch {
    }
    
    Print-Info 'Paso 3/4: Iniciando nuevos servicios...'
    Start-Services
    
    Print-Info 'Paso 4/4: Verificando servicios...'
    Start-Sleep -Seconds 5
    Show-Status
    
    Write-Host ''
    Print-Success '✨ Deployment completado exitosamente!'
}

function Run-Tests {
    Print-Info 'Ejecutando tests...'
    
    if (-not (Test-Path 'tests\test_api.py')) {
        Print-Warning 'No se encontraron tests en tests\test_api.py'
        return
    }
    
    try {
        docker compose exec flask-sanity-api pytest tests/ -v 2>&1
        if ($LASTEXITCODE -ne 0) {
            docker-compose exec flask-sanity-api pytest tests/ -v
        }
    } catch {
        docker-compose exec flask-sanity-api pytest tests/ -v
    }
    
    if ($LASTEXITCODE -eq 0) {
        Print-Success 'Tests ejecutados exitosamente'
    } else {
        Print-Error 'Algunos tests fallaron'
        exit 1
    }
}

function Show-Help {
    Print-Info 'Uso: .\docker-deploy.ps1 comando [servicio]'
    Write-Host ''
    Write-Host 'Comandos disponibles:' -ForegroundColor Yellow
    Write-Host '  build   - Construir las imágenes Docker'
    Write-Host '  start   - Iniciar todos los servicios'
    Write-Host '  stop    - Detener todos los servicios'
    Write-Host '  restart - Reiniciar todos los servicios'
    Write-Host '  logs    - Ver logs en tiempo real (logs [servicio])'
    Write-Host '  status  - Ver estado de los servicios'
    Write-Host '  clean   - Limpiar todo (incluye volúmenes)'
    Write-Host '  deploy  - Deployment completo a producción'
    Write-Host '  test    - Ejecutar tests'
    Write-Host ''
    Write-Host 'Ejemplos:' -ForegroundColor Cyan
    Write-Host '  .\docker-deploy.ps1 build'
    Write-Host '  .\docker-deploy.ps1 deploy'
    Write-Host '  .\docker-deploy.ps1 logs flask-sanity-api'
    Write-Host '  .\docker-deploy.ps1 status'
}

Print-Header

switch ($Command.ToLower()) {
    'build' {
        if (-not (Check-Docker)) { exit 1 }
        if (-not (Check-Env)) { exit 1 }
        Build-Images
    }
    'start' {
        if (-not (Check-Docker)) { exit 1 }
        if (-not (Check-Env)) { exit 1 }
        Create-Directories
        Start-Services
    }
    'stop' {
        Stop-Services
    }
    'restart' {
        if (-not (Check-Docker)) { exit 1 }
        Restart-Services
    }
    'logs' {
        Show-Logs -ServiceName $Service
    }
    'status' {
        Show-Status
    }
    'clean' {
        Clean-All
    }
    'deploy' {
        Deploy-Production
    }
    'test' {
        Run-Tests
    }
    default {
        Show-Help
    }
}

Write-Host ''