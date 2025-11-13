#!/bin/bash
# Bash script to start DIA Docker container
# This script ensures the container is properly configured with Google Cloud credentials

echo "========================================="
echo "Starting DIA Docker Container"
echo "========================================="
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "ERROR: .env file not found!"
    echo "Please create a .env file with required environment variables."
    exit 1
fi

# Check if Google Cloud credentials exist (Windows path converted for WSL/Git Bash)
CRED_PATH_WINDOWS="$APPDATA/gcloud/application_default_credentials.json"
if [ ! -f "$CRED_PATH_WINDOWS" ]; then
    echo "WARNING: Google Cloud credentials not found at:"
    echo "  $CRED_PATH_WINDOWS"
    echo "Please run: gcloud auth application-default login"
    echo ""
fi

# Stop any existing containers
echo "Stopping existing containers (if any)..."
docker-compose down 2>/dev/null

# Build and start the container
echo ""
echo "Building and starting container..."
docker-compose up -d --build

# Wait a moment for container to start
sleep 3

# Check container status
echo ""
echo "Container Status:"
docker-compose ps

echo ""
echo "========================================="
echo "Container started successfully!"
echo "Access the application at: http://localhost:5000"
echo "========================================="
echo ""
echo "Useful commands:"
echo "  View logs:     docker-compose logs -f"
echo "  Stop container: docker-compose down"
echo "  Restart:        docker-compose restart"
echo ""

