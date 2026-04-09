.PHONY: help docker-up docker-down docker-logs docker-build docker-clean docker-shell docker-test

help:
	@echo "FastAPI Docker Commands"
	@echo "======================="
	@echo "make docker-up        - Start Docker containers"
	@echo "make docker-down      - Stop Docker containers"
	@echo "make docker-build     - Build Docker images"
	@echo "make docker-logs      - View container logs"
	@echo "make docker-shell     - Open bash in app container"
	@echo "make docker-clean     - Remove containers, images, and volumes"
	@echo "make docker-test      - Run tests in container"

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-build:
	docker-compose up --build -d

docker-logs:
	docker-compose logs -f

docker-shell:
	docker-compose exec app bash

docker-clean:
	docker-compose down -v
	docker system prune -f

docker-test:
	docker-compose exec app pytest

.DEFAULT_GOAL := help
