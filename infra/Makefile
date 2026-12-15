
COMPOSE = docker compose --env-file .env -f compose.yml

WORKER_SERVICES = worker_a worker_b
APP_SERVICES = worker_a worker_b django fastapi nginx
WEB_SERVICES = django fastapi nginx
INFRA_SERVICES = mysql redis

.PHONY: help config ps

.PHONY: up-infra down-infra restart-infra
.PHONY: build build-worker-a build-worker-b build-django
.PHONY: up-worker-a down-worker-a
.PHONY: up-worker-b down-worker-b
.PHONY: up-django down-django
.PHONY: up-nginx down-nginx
.PHONY: up-workers down-workers
.PHONY: up-web down-web
.PHONY: up-app down-app
.PHONY: stop restart down clean

.PHONY: collect-static
.PHONY: logs logs-a logs-b logs-django logs-nginx
.PHONY: redis-cli

# --------------------------------------------------
# Help
# --------------------------------------------------

help:
	@echo "Infrastructure:"
	@echo "  make up-infra       Start MySQL and Redis"
	@echo "  make down-infra     Stop and remove MySQL and Redis"
	@echo "  make restart-infra  Restart MySQL and Redis"
	@echo ""
	@echo "Build:"
	@echo "  make build          Build all application images"
	@echo "  make build-worker-a Build WorkerA image"
	@echo "  make build-worker-b Build WorkerB image"
	@echo "  make build-django   Build Django image"
	@echo "  make build-fastapi  Build FastAPI image"
	@echo ""
	@echo "Individual services:"
	@echo "  make up-worker-a    Start WorkerA"
	@echo "  make down-worker-a  Stop and remove WorkerA"
	@echo "  make up-worker-b    Start WorkerB"
	@echo "  make down-worker-b  Stop and remove WorkerB"
	@echo "  make up-django      Start Django"
	@echo "  make down-django    Stop and remove Django"
	@echo "  make up-fastapi     Start FastAPI"
	@echo "  make down-fastapi   Stop and remove FastAPI"
	@echo "  make up-nginx       Start Nginx"
	@echo "  make down-nginx     Stop and remove Nginx"
	@echo ""
	@echo "Service groups:"
	@echo "  make up-workers     Start both workers"
	@echo "  make down-workers   Stop and remove both workers"
	@echo "  make up-web         Start Django and Nginx"
	@echo "  make down-web       Stop and remove Django and Nginx"
	@echo "  make up-app         Start all application services"
	@echo "  make down-app       Stop and remove all application services"
	@echo ""
	@echo "General:"
	@echo "  make config         Validate Compose configuration"
	@echo "  make ps             Show container status"
	@echo "  make stop           Stop all services"
	@echo "  make restart        Restart all services"
	@echo "  make down           Remove all containers and networks"
	@echo "  make clean          Remove containers, networks and volumes"
	@echo ""
	@echo "Utilities:"
	@echo "  make collect-static Collect Django static files"
	@echo "  make logs           Follow all service logs"
	@echo "  make logs-a         Follow WorkerA logs"
	@echo "  make logs-b         Follow WorkerB logs"
	@echo "  make logs-django    Follow Django logs"
	@echo "  make logs-fastapi   Follow FastAPI logs"
	@echo "  make logs-nginx     Follow Nginx logs"
	@echo "  make redis-cli      Open Redis CLI"

# --------------------------------------------------
# Configuration
# --------------------------------------------------

config:
	$(COMPOSE) config --quiet

ps:
	$(COMPOSE) ps -a

# --------------------------------------------------
# Infrastructure
# --------------------------------------------------

up-infra:
	$(COMPOSE) up -d $(INFRA_SERVICES)

down-infra:
	$(COMPOSE) stop $(INFRA_SERVICES)
	$(COMPOSE) rm -f $(INFRA_SERVICES)

restart-infra:
	$(COMPOSE) restart $(INFRA_SERVICES)

# --------------------------------------------------
# Build images
# --------------------------------------------------

build:
	$(COMPOSE) --profile application build

build-worker-a:
	$(COMPOSE) --profile application build worker_a

build-worker-b:
	$(COMPOSE) --profile application build worker_b

build-django:
	$(COMPOSE) --profile application build django

build-fastapi:
	$(COMPOSE) --profile application build fastapi

# --------------------------------------------------
# Individual application services
# --------------------------------------------------

up-worker-a:
	$(COMPOSE) --profile application up -d worker_a

down-worker-a:
	$(COMPOSE) stop worker_a
	$(COMPOSE) rm -f worker_a

up-worker-b:
	$(COMPOSE) --profile application up -d worker_b

down-worker-b:
	$(COMPOSE) stop worker_b
	$(COMPOSE) rm -f worker_b

up-django:
	$(COMPOSE) --profile application up -d django

down-django:
	$(COMPOSE) stop django
	$(COMPOSE) rm -f django

up-fastapi:
	$(COMPOSE) --profile application up -d fastapi

down-fastapi:
	$(COMPOSE) stop fastapi
	$(COMPOSE) rm -f fastapi

up-nginx:
	$(COMPOSE) --profile application up -d nginx

down-nginx:
	$(COMPOSE) stop nginx
	$(COMPOSE) rm -f nginx

# --------------------------------------------------
# Application groups
# --------------------------------------------------

up-workers:
	$(COMPOSE) --profile application up -d $(WORKER_SERVICES)

down-workers:
	$(COMPOSE) stop $(WORKER_SERVICES)
	$(COMPOSE) rm -f $(WORKER_SERVICES)

up-web:
	$(COMPOSE) --profile application up -d $(WEB_SERVICES)

down-web:
	$(COMPOSE) stop $(WEB_SERVICES)
	$(COMPOSE) rm -f $(WEB_SERVICES)

up-app:
	$(COMPOSE) --profile application up -d

down-app:
	$(COMPOSE) stop $(APP_SERVICES)
	$(COMPOSE) rm -f $(APP_SERVICES)

# --------------------------------------------------
# General lifecycle
# --------------------------------------------------

stop:
	$(COMPOSE) stop

restart:
	$(COMPOSE) restart

down:
	$(COMPOSE) down

clean:
	$(COMPOSE) down --volumes --remove-orphans

# --------------------------------------------------
# Django utilities
# --------------------------------------------------

collect-static:
	$(COMPOSE) exec django python manage.py collectstatic --noinput

# --------------------------------------------------
# Logs
# --------------------------------------------------

logs:
	$(COMPOSE) logs -f --tail=100

logs-a:
	$(COMPOSE) logs -f --tail=100 worker_a

logs-b:
	$(COMPOSE) logs -f --tail=100 worker_b

logs-django:
	$(COMPOSE) logs -f --tail=100 django

logs-fastapi:
	$(COMPOSE) logs -f --tail=100 fastapi

logs-nginx:
	$(COMPOSE) logs -f --tail=100 nginx

# --------------------------------------------------
# Redis
# --------------------------------------------------

redis-cli:
	$(COMPOSE) exec redis sh -c 'REDISCLI_AUTH="$$REDIS_PASSWORD" redis-cli'
