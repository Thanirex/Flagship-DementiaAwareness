# PowerShell script to start DIA Docker container
# This script ensures the container is properly configured with Google Cloud credentials

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Starting DIA Docker Container" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Check if .env file exists
if (-not (Test-Path .env)) {
    Write-Host "ERROR: .env file not found!" -ForegroundColor Red
    Write-Host "Please create a .env file with required environment variables." -ForegroundColor Yellow
    exit 1
}

# Check if Google Cloud credentials exist
$credPath = "$env:APPDATA\gcloud\application_default_credentials.json"
if (-not (Test-Path $credPath)) {
    Write-Host "WARNING: Google Cloud credentials not found at:" -ForegroundColor Yellow
    Write-Host "  $credPath" -ForegroundColor Yellow
    Write-Host "Please run: gcloud auth application-default login" -ForegroundColor Yellow
    Write-Host ""
}

# Stop any existing containers
Write-Host "Stopping existing containers (if any)..." -ForegroundColor Yellow
docker-compose down 2>$null

# Build and start the container
Write-Host ""
Write-Host "Building and starting container..." -ForegroundColor Green
docker-compose up -d --build

# Wait a moment for container to start
Start-Sleep -Seconds 3

# Check container status
Write-Host ""
Write-Host "Container Status:" -ForegroundColor Cyan
docker-compose ps

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Container started successfully!" -ForegroundColor Green
Write-Host "Access the application at: http://localhost:5000" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Useful commands:" -ForegroundColor Yellow
Write-Host "  View logs:     docker-compose logs -f" -ForegroundColor White
Write-Host "  Stop container: docker-compose down" -ForegroundColor White
Write-Host "  Restart:        docker-compose restart" -ForegroundColor White
Write-Host ""

