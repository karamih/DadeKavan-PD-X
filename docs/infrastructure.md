# Infrastructure and deployment

## Overview

Infrastructure and deployment configuration is centralized in `infra/`:

- `compose.yml` — MySQL, Redis, workers, Django, FastAPI, and Nginx services.
- `Dockerfile` — shared Python application image build.
- `nginx/default.conf` — reverse-proxy and static/media routing.
- `Makefile` — common build, start, stop, log, and maintenance commands.
- `.env.example` — documented environment-variable template.
- `migrations/` — Alembic environment and market-data migration scripts.

The actual `.env` file is local and contains secrets; it must not be committed.

## Compose topology

The infrastructure services are MySQL and Redis. Application services are grouped under the Compose `application` profile, allowing the infrastructure to be started independently from the workers and web applications.

Application services include Worker A, Worker B, Django, FastAPI, and Nginx. The Python services use the shared build definition so their runtime dependencies and base image remain consistent.

## Container networking and ports

Within the Compose network, services communicate through service DNS names and container ports:

- MySQL: `mysql:3306`
- Redis: `redis:6379`
- Django: `django:8000`
- FastAPI: `fastapi:8000`

Host-mapped ports are for development access from outside Docker. The configured host mappings discussed for this project are MySQL `6206`, Redis `6204`, and FastAPI `6288`.

Do not configure a container to connect to MySQL using the host port. Containers should use `mysql:3306`.

## Environment configuration

Compose's `--env-file` option loads values for Compose interpolation. It does not automatically inject every variable into every container. Each service receives the variables it needs through its `environment` or `env_file` configuration.

The configuration distinguishes local-host connection values from container-network values. In particular, the database host/port are `127.0.0.1:6206` for a local process and `mysql:3306` for a containerized process.

The Django and FastAPI secrets are configured independently. FastAPI's configured secret is used by the API-key authentication dependency. Requests include the key in the `X-API-Key` header.

## Starting the stack

From the `infra/` directory, start the infrastructure services:

```powershell
docker compose --env-file .env -f compose.yml up -d mysql redis
```

Use the Makefile for the application services and common workflows. The project includes targets for the full application stack (`up-app`), web services (`up-web`), and workers (`up-workers`), as well as corresponding stop, build, and log targets.

For example, from the repository root:

```powershell
make -C infra up-app
make -C infra up-web
make -C infra up-workers
```

The Makefile is the source of truth for the exact target behavior. In particular, the application stop targets are designed to stop application services without unnecessarily tearing down the database and Redis infrastructure.

## Nginx routing

Nginx is based on the official `nginx:stable` image; it does not need a project-specific Dockerfile.

### Django

- `/app/` is proxied to `django:8000`.
- `/app` redirects to `/app/`.
- `/app/static/` is served from the mounted Django `staticfiles` directory.
- `/app/media/` is served from the mounted Django media directory.

Django is configured with `FORCE_SCRIPT_NAME = "/app"`, `STATIC_URL = "/app/static/"`, and `MEDIA_URL = "/app/media/"` so URL generation matches the reverse-proxy prefix.

The Django proxy configuration strips the `/app/` prefix when forwarding the request to Django. This is intentional because Django's application routes are defined without that deployment prefix.

### FastAPI

- `/api/` is proxied to `fastapi:8000`.
- `/api` redirects to `/api/`.
- FastAPI declares its docs and OpenAPI paths under `/api/`.

The FastAPI `proxy_pass` preserves the `/api/` prefix. Do not add a trailing slash to that upstream URL without also revisiting FastAPI's route and docs configuration.

## Static and media files

Django's `collectstatic` output is stored in `django/staticfiles/` and mounted read-only into Nginx. User uploads are stored under `django/media/`; Nginx serves them and FastAPI receives a read-only mount to access profile photos for its Base64 photo endpoint.

These are runtime/generated or user-uploaded files. They are excluded from source control and should be backed up separately if the deployment requires persistence.

Collect static files from the `infra/` directory:

```powershell
docker compose --env-file .env -f compose.yml exec django python manage.py collectstatic --noinput
```

## Health and diagnostics

Useful checks include:

- `docker compose ps` — inspect service state.
- `docker compose logs -f --tail=100 worker_a` — inspect collection/publication.
- `docker compose logs -f --tail=100 worker_b` — inspect subscription and persistence.
- `docker compose logs -f --tail=100 django` — inspect Django/Gunicorn.
- `docker compose logs -f --tail=100 fastapi` — inspect FastAPI/Uvicorn.
- `docker compose logs -f --tail=100 nginx` — inspect proxy and static/media routing.

Run these Compose commands from `infra/` with the same `--env-file .env -f compose.yml` options used to start the stack.

## Destructive operations

Review the Makefile before using cleanup targets. The `clean` target is destructive: it removes Compose volumes as well as containers/orphans, which can delete the MySQL data volume. Do not use it as a routine restart command.
