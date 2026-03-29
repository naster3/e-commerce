param(
    [Parameter(Position = 0)]
    [string]$Command = "help"
)

function Write-Info([string]$Message) {
    Write-Host ("[INFO] " + $Message) -ForegroundColor Cyan
}

function Write-Success([string]$Message) {
    Write-Host ("[OK] " + $Message) -ForegroundColor Green
}

function Write-ErrorMessage([string]$Message) {
    Write-Host ("[ERROR] " + $Message) -ForegroundColor Red
}

function Ensure-Docker {
    try {
        docker --version | Out-Null
        docker compose version | Out-Null
        return $true
    } catch {
        Write-ErrorMessage "Docker o docker compose no estan disponibles."
        return $false
    }
}

function Start-Services {
    docker compose up --build -d
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMessage "No fue posible iniciar el stack."
        exit 1
    }
    Write-Success "Stack iniciado."
    Write-Info "Auth Service: http://localhost:5000"
}

function Stop-Services {
    docker compose down
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMessage "No fue posible detener el stack."
        exit 1
    }
    Write-Success "Stack detenido."
}

function Show-Logs {
    docker compose logs -f
}

function Show-Status {
    docker compose ps
}

function Clean-Stack {
    docker compose down -v
}

if (-not (Ensure-Docker)) {
    exit 1
}

switch ($Command.ToLower()) {
    "start" { Start-Services }
    "stop" { Stop-Services }
    "restart" {
        Stop-Services
        Start-Services
    }
    "logs" { Show-Logs }
    "status" { Show-Status }
    "clean" { Clean-Stack }
    default {
        Write-Info "Uso: .\docker-deploy.ps1 [start|stop|restart|logs|status|clean]"
    }
}
