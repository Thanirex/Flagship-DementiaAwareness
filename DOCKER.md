# Docker Setup Guide

This guide explains how to run the DIA (Dementia Information Assistant) application using Docker.

## Prerequisites

- Docker installed ([Install Docker](https://docs.docker.com/get-docker/))
- Docker Compose installed (usually comes with Docker Desktop)
- Google Cloud credentials configured
- `.env` file with required environment variables

## Quick Start

### 1. Create `.env` file

Copy the example environment file and fill in your values:

```bash
# Create .env file with your configuration
BASE_URL=http://localhost:5000
PORT=5000
HOST=0.0.0.0
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=asia-south1
RAG_CORPUS=your-rag-corpus-path
```

### 2. Google Cloud Authentication

You have two options for Google Cloud authentication:

#### Option A: Application Default Credentials (Recommended for local dev)

Before running Docker, authenticate with Google Cloud:

```bash
gcloud auth application-default login
gcloud auth application-default set-quota-project YOUR_PROJECT_ID
```

The credentials will be automatically picked up by the container.

#### Option B: Service Account Key File

1. Create a service account key file and save it as `gcloud-credentials.json`
2. Update `docker-compose.yml` to mount the credentials file
3. Set `GOOGLE_APPLICATION_CREDENTIALS` environment variable

### 3. Build and Run

```bash
# Build and start the container
docker-compose up --build

# Or run in detached mode
docker-compose up -d --build
```

The application will be available at `http://localhost:5000`

### 4. View Logs

```bash
# View logs
docker-compose logs -f

# View logs for specific service
docker-compose logs -f dia-web
```

### 5. Stop the Container

```bash
# Stop containers
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

## Production Deployment

For production, use the production compose file:

```bash
# Build for production
docker-compose -f docker-compose.prod.yml build

# Run in production mode
docker-compose -f docker-compose.prod.yml up -d
```

Make sure to:
- Set proper `BASE_URL` in `.env.prod`
- Use secure credentials management (e.g., Docker secrets, environment variables)
- Configure proper networking and firewall rules
- Set up SSL/TLS certificates if needed

## Docker Commands Reference

```bash
# Build the image
docker build -t dia-dementia-assistant .

# Run container manually
docker run -p 5000:5000 --env-file .env dia-dementia-assistant

# Execute commands in running container
docker-compose exec dia-web bash

# View container status
docker-compose ps

# Restart container
docker-compose restart

# Rebuild after code changes
docker-compose up --build
```

## Troubleshooting

### Container won't start

1. Check logs: `docker-compose logs dia-web`
2. Verify `.env` file exists and has correct values
3. Ensure Google Cloud credentials are properly configured
4. Check if port 5000 is already in use

### Google Cloud Authentication Errors

- Verify `GOOGLE_CLOUD_PROJECT` is set correctly
- Check that `GOOGLE_CLOUD_LOCATION` matches your RAG corpus location
- Ensure you have proper permissions for Vertex AI
- Try authenticating with `gcloud auth application-default login`

### Environment Variables Not Loading

- Ensure `.env` file is in the project root
- Check that `.env` file has proper format (no spaces around `=`)
- Verify file permissions allow Docker to read it

## Health Check

The container includes a health check that verifies the application is running:

```bash
# Check container health
docker-compose ps
```

The health check runs every 30 seconds and will restart the container if it fails.

## Volume Mounts

- `.env` file is mounted as read-only for configuration
- Logs are stored in the container (consider mounting a volume for persistent logs)

## Network Configuration

By default, the application binds to `0.0.0.0:5000` inside the container, making it accessible from the host machine via `localhost:5000`.

For production, you may want to:
- Use a reverse proxy (nginx, traefik)
- Configure proper firewall rules
- Use Docker networks for service isolation

