# FastAPI application

## Purpose

FastAPI provides the machine-facing HTTP API. It exposes read operations for user profile/photo information and stored market-data snapshots. All routes are protected by an API-key dependency using the `X-API-Key` header.

Swagger UI is available at `/api/docs`, ReDoc at `/api/redoc`, and the OpenAPI document at `/api/openapi.json` in the configured application path.

## Application structure

```text
fastapi/app/
├── api/
│   ├── endpoints/
│   │   ├── rtds.py
│   │   └── users.py
│   ├── dependencies.py
│   └── router.py
├── core/
│   ├── config.py
│   └── exceptions.py
├── db/
│   ├── base.py
│   ├── dependencies.py
│   └── session.py
├── models/
│   └── user.py
├── repositories/
│   ├── rtds.py
│   └── user.py
├── schema/
│   ├── rtds.py
│   └── users.py
├── services/
│   ├── rtds.py
│   └── user.py
└── main.py
```

The `schema/` directory contains Pydantic API contracts; `models/` contains SQLAlchemy ORM mappings. They serve different purposes and should not be conflated.

## Authentication

The application applies a shared API-key dependency to its routes. The key is supplied in the `X-API-Key` header and compared against the configured secret using a constant-time comparison (`secrets.compare_digest`). The secret is loaded from environment configuration and should never be hard-coded or committed.

## Configuration and database sessions

FastAPI has its own settings class and async SQLAlchemy engine/session setup. It uses the `mysql+asyncmy` driver and reads the database connection settings from environment variables.

A request-scoped dependency yields an `AsyncSession` to repositories/services. Database connection values differ by execution environment:

- local process: `127.0.0.1:6206`;
- Compose container: `mysql:3306`.

The FastAPI user ORM mapping uses a FastAPI-local declarative base. The RTDS repository imports the shared market-data models from `workers/core/db/models`. The workers directory is made importable locally through the project-root `PYTHONPATH`, and in Docker through the `/app/workers` mount and `PYTHONPATH=/app`.

## Layer responsibilities

- `api/endpoints/`: HTTP path parameters, query parameters, dependencies, status codes, and response serialization.
- `repositories/`: SQLAlchemy queries and data retrieval.
- `services/`: application workflows, not-found handling, pagination decisions, and photo-file handling.
- `schema/`: Pydantic request/response contracts.
- `models/`: SQLAlchemy mappings.
- `core/`: configuration and application exceptions.
- `db/`: engine, declarative base, and request-scoped session dependency.

Database query construction belongs in repositories rather than being embedded in endpoint functions. Service classes coordinate repository operations and apply application-level rules.

## User endpoints

### Profile

`GET /api/users/get/profile/{userid}`

Returns the requested user's profile fields. The response intentionally excludes credentials and photo bytes. If the user does not exist, the service raises the user-not-found application exception and the API returns a not-found response.

### Photo

`GET /api/users/get/photo/{userid}`

Returns the profile photo as Base64 together with its content type and user ID. The service:

1. Retrieves the user through the repository.
2. Checks that a photo path is present.
3. Resolves the path beneath the configured media root and rejects paths that escape that root.
4. Checks that the file exists.
5. Reads the file without blocking the event loop by using a threadpool helper.
6. Base64-encodes the bytes and determines the content type from the filename.

A missing user or unavailable photo results in a not-found response.

## Market-data endpoints

The API provides current and historical order-book data by instrument code and by symbol.

| Endpoint | Lookup key | Result |
|---|---|---|
| `GET /api/RTDS/get/current/{instrument_code}` | Instrument code | Latest snapshot and levels |
| `GET /api/RTDS/get/current/by-symbol/{symbol}` | Symbol | Latest snapshot and levels |
| `GET /api/RTDS/get/historical/{instrument_code}` | Instrument code | Historical snapshots |
| `GET /api/RTDS/get/historical/by-symbol/{symbol}` | Symbol | Historical snapshots |

The repository uses SQLAlchemy `select()` statements and eager-loads snapshot levels for response serialization. The service resolves the requested instrument to its internal database ID before retrieving snapshots.

### Current snapshot behavior

The current-snapshot query sorts by `fetched_at` descending and then by snapshot ID descending, and returns the first row. The ID tie-breaker makes the ordering deterministic when timestamps match.

If the instrument does not exist, the API returns not found. If the instrument exists but has no stored snapshot, the current-snapshot operation returns not found.

### Historical query parameters

Historical endpoints support:

- `limit`: page size, default 100, bounded from 1 to 500;
- `cursor_fetched_at`: timestamp of the last item from the previous page;
- `cursor_id`: ID of the last item from the previous page;
- `start_date`: optional lower time bound;
- `end_date`: optional upper time bound.

The cursor fields must be supplied together. The date range is validated so the start does not occur after the end.

The repository fetches `limit + 1` rows. The extra row determines whether another page exists. The response includes the requested page, `has_more`, and the next cursor values when another page is available.

Pagination sorts by `fetched_at` descending and then `id` descending. The cursor condition uses both fields so snapshots with identical timestamps are not skipped or duplicated between pages.

If the instrument exists but no snapshots match the filters, the historical endpoint returns an empty collection rather than treating the instrument as missing.

## Error handling

Application-specific exceptions are defined in `core/exceptions.py`, including user, photo, instrument, and snapshot not-found cases. Endpoint/service handling translates these conditions into appropriate HTTP responses rather than leaking internal exceptions.

## Local development

From the repository root in PowerShell, the tested local development command is:

```powershell
$env:PYTHONPATH = (Get-Location).Path
uv run --directory fastapi fastapi dev app/main.py --host 127.0.0.1 --port 6288
```

The API docs are then available at `http://127.0.0.1:6288/api/docs`. Ensure the local environment file points to the host-mapped MySQL port and contains the required FastAPI settings.

## Docker integration

The FastAPI Compose service runs Uvicorn on container port 8000. It receives `PYTHONPATH=/app`, mounts the FastAPI source, mounts the shared `workers` package read-only for market-data ORM imports, and mounts Django media read-only for profile-photo access.

Nginx forwards `/api/` to the FastAPI service while preserving the prefix. In the current development configuration, FastAPI also has a direct host port mapping (`6288:8000`); this can be removed in a deployment where access should be available only through Nginx.

FastAPI does not run migrations or call `create_all()` for Django's user table or the shared market-data tables. Django and Alembic retain ownership of their respective schemas.
