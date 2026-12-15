# Architecture and design decisions

## System context

The project is split into three application concerns:

1. A data-ingestion pipeline that collects and stores market order-book snapshots.
2. A Django application that manages human users and their profile information.
3. A FastAPI application that exposes machine-consumable user and market-data endpoints.

Docker Compose provides the runtime network and infrastructure. Nginx is the external HTTP entry point for the two web applications.

## High-level data flow

```text
                    TSETMC data source
                            |
                            v
                  Worker A (collector)
                 resolve / fetch / normalize
                            |
                            v
                     Redis Pub/Sub
                            |
                            v
                  Worker B (consumer)
                  validate / persist
                            |
                            v
                          MySQL
                       /         \
                      v           v
                 FastAPI       Django
              read-only API   user/auth UI
                      \           /
                       v         v
                           Nginx
                    /app/         /api/
```

Nginx routes `/app/` to Django and `/api/` to FastAPI. FastAPI can also be reached directly on its mapped development port while that port remains exposed in Compose.

## Component responsibilities

### Worker A

Worker A is responsible for acquiring order-book data. Its modules separate external I/O from orchestration and domain-level processing:

- `adapters/`: concrete HTTP client and Redis publisher implementations.
- `ports/`: interfaces describing external capabilities used by the worker.
- `services/`: instrument registry/resolution and order-book retrieval logic.
- `constants/`: provider endpoint and configured symbol information.
- `orchestrator.py`: coordinates periodic collection and publication.
- `main.py`: application entry point.

The polling interval discussed and implemented for the collector is 350 milliseconds (0.35 seconds).

### Worker B

Worker B consumes the event stream and persists snapshots:

- `adapters/redis_subscriber.py`: Redis Pub/Sub subscription.
- `services/event_processor.py`: processes incoming events.
- `repositories/order_book_repository.py`: database persistence operations.
- `main.py`: worker entry point.

This separation keeps Redis transport handling, event processing, and database persistence from becoming one tightly coupled module.

### Shared worker core

`workers/core/` contains cross-worker infrastructure and contracts:

- `config/`: common settings and Redis, MySQL, and Worker A configuration.
- `db/`: SQLAlchemy base, session/dependency support, and market-data ORM models.
- `redis/`: Redis client support.
- `schema/`: event, instrument, and order-book data contracts.

### Django

Django owns user registration, authentication, profile editing, and profile-photo upload. It is the system of record for the user table and Django authentication schema.

### FastAPI

FastAPI exposes a protected API for reading user profile/photo data and market-data snapshots. It uses repositories and services so endpoint functions do not contain raw SQL or filesystem workflow logic.

### Infrastructure

`infra/` contains Docker Compose, the shared Python Dockerfile, Nginx configuration, Makefile tasks, and Alembic migrations. This keeps deployment and operational configuration out of the application packages.

## Architectural decisions

### Redis Pub/Sub between workers

Worker A publishes normalized events and Worker B subscribes to them. This provides loose coupling: the collector does not need to know how the consumer stores data, and the consumer does not need to know how TSETMC is queried.

The selected transport is Redis Pub/Sub. It is a lightweight publish/subscribe mechanism, not a persistent queue. The implementation's behavior should therefore be understood as live event distribution rather than guaranteed replay of messages published while a subscriber is unavailable.

### Versioned event contract

Events include an event type and schema version alongside the snapshot payload. This makes the message boundary explicit and provides a place to evolve the payload contract while keeping producer and consumer responsibilities separate.

### Repository and service layers

The API and worker code separates responsibilities:

- **Endpoint / entry-point layer:** transport-specific input and output, HTTP status codes, and application startup.
- **Service layer:** application workflows and business-level decisions.
- **Repository layer:** database query and persistence operations.
- **Adapter layer:** external system integrations such as HTTP and Redis.

This keeps database queries out of FastAPI views/endpoints and makes each part easier to reason about and change independently.

### Separate ownership of user and market-data schemas

Django migrations own the user/authentication tables. Alembic owns the market-data schema (`instruments`, `RTDS`, and `order_book_levels`). FastAPI maps the user table for reading but does not create or migrate it.

The FastAPI user ORM model uses a separate SQLAlchemy declarative base. Market-data ORM models are imported from the shared worker package. Separate declarative metadata registries do not prevent models from querying the same database through a compatible SQLAlchemy session.

### Local media storage

Profile photos are stored on the local filesystem under Django's media directory. Nginx serves the media URL, while FastAPI can read the same mounted directory to return a Base64 representation. This is the current assignment implementation; object storage is not configured.

### Nginx path handling

Django is mounted under `/app/` and configured with `FORCE_SCRIPT_NAME = "/app"`. Nginx's Django `proxy_pass` uses a trailing slash so the `/app/` prefix is removed when forwarding to Django. FastAPI is mounted under `/api/`; its proxy configuration preserves the `/api/` prefix so FastAPI's declared routes and docs paths remain aligned.

## Important boundaries

- Redis transports events; MySQL is the persistent store for market snapshots.
- Django owns user lifecycle and authentication.
- FastAPI provides API access and does not replace Django's user-management responsibilities.
- Alembic manages market-data schema changes; Django migrations manage Django-owned tables.
- Nginx is the public-facing reverse proxy in the containerized setup.
