Write-Host "Construyendo imágenes Docker..." -ForegroundColor Yellow
docker-compose build

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✓ Imágenes construidas exitosamente" -ForegroundColor Green
} else {
    Write-Host "`n✗ Error al construir imágenes" -ForegroundColor Red
    exit 1
}
