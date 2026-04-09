# Docker Setup Guide

This project is configured to run with Docker and Docker Compose. Follow the steps below to get started.

## Prerequisites

- Docker: [Install Docker](https://docs.docker.com/get-docker/)
- Docker Compose: [Install Docker Compose](https://docs.docker.com/compose/install/)

## Quick Start

### 1. Build and Start Services

```bash
# Navigate to project directory
cd /Users/istkhar/Projects/python-project

# Build Docker images and start services
docker-compose up --build
```

### 2. Access Your Application

- **FastAPI Application**: http://localhost:8000
- **API Documentation (Swagger)**: http://localhost:8000/docs
- **Alternative Docs (ReDoc)**: http://localhost:8000/redoc
- **MySQL Database**: localhost:3306

### 3. Common Docker Compose Commands

```bash
# Start services in background
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f

# View logs for specific service
docker-compose logs -f app

# Execute command in running container
docker-compose exec app bash

# Rebuild images
docker-compose up --build

# Remove volumes (WARNING: deletes database!)
docker-compose down -v
```

## Environment Variables

The project uses `.env.docker` file for Docker environment configuration:

- `DATABASE_URL`: Connection string for MySQL
- `DB_USER`: MySQL username
- `DB_PASSWORD`: MySQL password
- `DB_NAME`: Database name
- `MYSQL_ROOT_PASSWORD`: MySQL root password

## File Structure

- **Dockerfile**: Defines the FastAPI application container
- **docker-compose.yml**: Orchestrates app and database services
- **.env.docker**: Environment variables for Docker
- **.dockerignore**: Files/folders to exclude from Docker image

## How It Works

### Dockerfile
1. Uses Python 3.11 as base image
2. Sets working directory to `/app`
3. Installs system dependencies (gcc)
4. Copies and installs Python requirements
5. Copies project files
6. Runs FastAPI with uvicorn on port 8000

### docker-compose.yml
**Services:**
- **app**: FastAPI application
  - Builds from Dockerfile
  - Exposes port 8000
  - Depends on db service
  - Mounts volume for live code reload
  - Health check enabled

- **db**: MySQL 8.0 database
  - Pre-configured image
  - Exposes port 3306
  - Persistent volume for data
  - Health check enabled

**Networks:**
- Custom bridge network (`app_network`) for service communication

**Volumes:**
- `mysql_data`: Persistent storage for database
- `.:/app`: Project directory for live code updates

## Database Connection

Inside the container, the app connects to MySQL using:
```
mysql+pymysql://root:Istkhar@#$1230@db:3306/python
```

The hostname is `db` (service name) instead of `localhost` because Docker Compose creates an internal network DNS.

## Troubleshooting

**Port already in use:**
```bash
# Change ports in docker-compose.yml or stop conflicting services
docker-compose down
```

**Database connection errors:**
```bash
# Check if db container is healthy
docker-compose ps

# View database logs
docker-compose logs db
```

**Code changes not reflecting:**
- The volume is mounted for live reload
- Restart the app container if needed:
```bash
docker-compose restart app
```

**Data persistence:**
- Database data is stored in `mysql_data` volume
- To reset database: `docker-compose down -v`
