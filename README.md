# Real-Time Data Pipeline

A containerized real-time market-data pipeline that collects order-book data from TSETMC, distributes snapshots through Redis Pub/Sub, persists them in MySQL, and exposes the stored data through a FastAPI interface. A Django application provides user registration, authentication, and profile management.

## Project capabilities

- **Worker A — data collection:** resolves the configured instruments, periodically fetches order-book data from TSETMC, normalizes the provider response, and publishes versioned events to Redis.
- **Worker B — data ingestion:** subscribes to the Redis channel, validates/processes incoming events, and persists instruments, snapshots, and order-book levels in MySQL.
- **Django — user-facing application:** supports sign-up, login/logout, profile viewing, and profile editing, including a locally stored profile photo.
- **FastAPI — machine-facing API:** provides API-key-protected endpoints for user profile/photo data and current/historical order-book data.
- **Nginx — reverse proxy:** routes `/app/` to Django and `/api/` to FastAPI, and serves Django static and media files.

## Technology stack

| Area | Technology |
|---|---|
| Language | Python |
| Python environment / package workflow | pip |
| Async HTTP client | aiohttp |
| Validation and settings | Pydantic / pydantic-settings |
| Message distribution | Redis Pub/Sub |
| Relational database | MySQL |
| ORM and async database access | SQLAlchemy 2.x, asyncmy |
| Schema migrations | Alembic |
| User web application | Django |
| Machine-facing API | FastAPI, Uvicorn |
| Django application server | Gunicorn |
| Reverse proxy | Nginx |
| Containerization | Docker / Docker Compose |

## Repository layout

```text
.
├── django/                 # Django project
├── fastapi/                # FastAPI application
├── infra/                  # Compose, Nginx, ...
├── workers/                # Worker A, Worker B
├── alembic.ini             # Alembic configuration
├── requirements.txt        # Runtime dependencies
├── .dockerignore
├── .gitignore
└── .pre-commit-config.yaml
```

The detailed module responsibilities are described in [docs/architecture.md](docs/architecture.md).

## Requirements

- Docker Engine and Docker Compose plugin.
- Git.
- Access to the TSETMC data source and network access to the configured endpoints.

The project was developed and tested with Python 3.15.0 in the local development environment. Container images use the Python version declared by the Docker build configuration; check `infra/Dockerfile` for the authoritative container base image.

## Configuration

1. From the repository root, copy `infra/.env.example` to `infra/.env`.
2. Fill in the required values in `infra/.env`. Do not commit this file.
3. Review the service-specific settings and ports before starting the stack.

The environment file contains credentials and secrets. Keep real values out of source control and out of shared logs/screenshots. Compose uses the environment file for variable interpolation; values required inside containers are passed through the service configuration in `infra/compose.yml`.

Typical service networking:

| Service | Address from another Compose service | Host development port |
|---|---|---|
| MySQL | `mysql:3306` | `127.0.0.1:6206` |
| Redis | `redis:6379` | `127.0.0.1:6204` |
| FastAPI | `fastapi:8000` | `127.0.0.1:6288` (direct development access) |
| Django | `django:8000` | routed through Nginx |
| Nginx | `nginx:80` | `localhost:80` |

Use the internal container ports for service-to-service connections. For example, a container connects to MySQL at `mysql:3306`, not the host-mapped port `6206`.

## Running with Docker Compose

Run the following commands from the repository root in PowerShell or another shell.

Start the infrastructure services from the repository root:

```powershell
docker compose --env-file infra/.env -f infra/compose.yml up -d mysql redis
```

Alternatively, run the commands from `infra/`:

```powershell
cd infra
docker compose --env-file .env -f compose.yml up -d mysql redis
```

Build and start the application profile using the project Makefile:

```powershell
make up-app
```

The Makefile provides targets for starting/stopping infrastructure and application services, building individual applications, viewing service logs, and collecting Django static files. Run `make` or inspect `infra/Makefile` to see the exact available targets.

To start only the web-facing services, the Makefile includes an `up-web` target. To start only the workers, it includes an `up-workers` target.

## Application URLs

When the complete application stack is running:

- Django: <http://localhost/app/>
- FastAPI Swagger UI through Nginx: <http://localhost/api/docs>
- FastAPI ReDoc through Nginx: <http://localhost/api/redoc>

FastAPI endpoints require the `X-API-Key` request header. Use the configured API key from your local environment; do not put the key in this README or commit it.

## Database migrations and static files

Alembic migrations for the market-data schema are stored in `infra/migrations/versions/` and are configured through the root `alembic.ini`.

Django owns its authentication/user schema and its Django migrations are stored in `django/apps/accounts/migrations/`. Apply Django migrations inside the Django container:

```powershell
docker compose --env-file .env -f compose.yml exec django python manage.py migrate
```

Collect Django static assets for Nginx to serve:

```powershell
docker compose --env-file .env -f compose.yml exec django python manage.py collectstatic --noinput
```

These commands assume the current directory is `infra/`. The Django media directory is local to the project and is mounted for Nginx and read-only into FastAPI where needed. Static build output and media content are runtime data and should not be treated as source code.

## API overview

### User endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/users/get/profile/{userid}` | Returns public profile fields; excludes credentials and photo bytes. |
| GET | `/api/users/get/photo/{userid}` | Returns the user's profile photo as Base64 with its content type. |

### Real-time data endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/RTDS/get/current/{instrument_code}` | Latest stored snapshot for an instrument code. |
| GET | `/api/RTDS/get/current/by-symbol/{symbol}` | Latest stored snapshot for a symbol. |
| GET | `/api/RTDS/get/historical/{instrument_code}` | Historical snapshots for an instrument code. |
| GET | `/api/RTDS/get/historical/by-symbol/{symbol}` | Historical snapshots for a symbol. |

Historical endpoints support bounded page sizes, cursor pagination, and optional date filtering. See [docs/fastapi.md](docs/fastapi.md) for request parameters and response behavior.

## Design notes

- Redis Pub/Sub is used as the transport between the two workers. It provides decoupled, low-latency message distribution; it is not a durable message queue.
- Worker A and Worker B communicate through a versioned event contract rather than sharing in-process objects.
- SQLAlchemy models for market data are shared from `workers/core/db/models` and are reused by FastAPI for read access.
- Django owns the user/authentication tables. FastAPI maps the required user columns for read-only API operations; it does not create or migrate those tables.
- The FastAPI user model has its own declarative base, separate from the workers' SQLAlchemy base. Both sets of models can be queried through the same database session/engine when they target the same database.
- Repository classes encapsulate database queries; service classes implement application-level workflows; API endpoint modules handle HTTP concerns and response contracts.
- User-uploaded profile images are stored locally under Django's media directory. No object-storage service is part of the current implementation.

## Further documentation

- [Architecture](docs/architecture.md)
- [Workers and data flow](docs/workers.md)
- [Infrastructure and deployment](docs/infrastructure.md)
- [Database and migrations](docs/database.md)
- [Django application](docs/django.md)
- [FastAPI application](docs/fastapi.md)
