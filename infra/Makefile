
COMPOSE = docker compose --env-file .env -f compose.yml

.PHONY: help config up down stop restart build up-app down-app worker-a logs logs-a logs-b ps clean redis-cli

help:
	@echo "Available commands:"
	@echo "  make config       Validate Compose configuration"
	@echo "  make up           Start MySQL and Redis"
	@echo "  make down         Stop and remove containers"
	@echo "  make stop         Stop running containers"
	@echo "  make restart      Restart infrastructure"
	@echo "  make build        Build Python application image"
	@echo "  make worker-a     Build and start WorkerA"
	@echo "  make up-app       Start all application services"
	@echo "  make down-app     Stop and remove all application services"
	@echo "  make logs         Follow all service logs"
	@echo "  make logs-a       Follow WorkerA logs"
	@echo "  make logs-b       Follow WorkerB logs"
	@echo "  make clean        Remove containers and volumes"
	@echo "  redis-cli         Exceute redis-cli environemt"

config:
	$(COMPOSE) config --quiet

up:
	$(COMPOSE) up -d mysql redis

down:
	$(COMPOSE) down

stop:
	$(COMPOSE) stop

restart:
	$(COMPOSE) restart mysql redis

build:
	$(COMPOSE) --profile application build

worker-a:
	$(COMPOSE) --profile application up -d --build worker_a

up-app:
	$(COMPOSE) --profile application up -d

down-app:
	$(COMPOSE) --profile application down

logs:
	$(COMPOSE) logs -f --tail=100

logs-a:
	$(COMPOSE) logs -f --tail=100 worker_a

logs-b:
	$(COMPOSE) logs -f --tail=100 worker_b

clean:
	$(COMPOSE) down --volumes --remove-orphans

redis-cli:
	$(COMPOSE) exec redis sh -c 'REDISCLI_AUTH="$$REDIS_PASSWORD" redis-cli'
