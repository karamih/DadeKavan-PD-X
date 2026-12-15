# Database and persistence

## Database responsibilities

The project uses MySQL for persistent application data. Two different migration systems own different parts of the schema:

- **Django migrations** own Django's user and authentication tables, including `accounts_user`.
- **Alembic migrations** own the market-data tables used by Worker B and read by FastAPI.

Do not use Alembic to manage Django-owned tables, and do not use Django migrations to manage the market-data tables.

## Market-data schema

The market-data relational model is:

```text
instruments
    |
    | one-to-many
    v
RTDS
    |
    | one-to-many
    v
order_book_levels
```

### `instruments`

Stores instrument metadata used to identify and describe a traded instrument. The model includes:

- primary key `id`
- unique `instrument_code`
- `symbol`
- `full_name`
- `flow`
- `market_segment`

The instrument code is the stable unique identifier used to associate incoming snapshots with an instrument.

### `RTDS`

Stores an individual order-book snapshot. It includes:

- primary key `id`
- `instrument_id`, a foreign key to `instruments.id`
- `fetched_at`
- `received_at`

An index on `(instrument_id, fetched_at)` supports retrieval of snapshots for a particular instrument in time order. The table was originally created under the name `order_book_snapshots` and subsequently renamed to `RTDS` by a separate migration. The rename migration is retained rather than rewriting the original migration history.

### `order_book_levels`

Stores the individual bid/ask levels associated with a snapshot. It includes:

- primary key `id`
- `snapshot_id`, a foreign key to `RTDS.id`
- `level`
- `buy_volume`, `buy_orders`, `buy_price`
- `sell_price`, `sell_orders`, `sell_volume`

A uniqueness constraint on `(snapshot_id, level)` prevents duplicate level numbers within one snapshot. The snapshot foreign key cascades deletion to its levels.

## SQLAlchemy model ownership

The market-data SQLAlchemy base, session support, and models live under `workers/core/db/`. Worker B uses these models for persistence. FastAPI imports the same market-data ORM models for read queries rather than maintaining duplicate mappings.

FastAPI's user mapping is separate under `fastapi/app/models/user.py` and uses `fastapi/app/db/base.py`. It maps selected columns from Django's `accounts_user` table for API read operations. This separate declarative base is intentional; it does not imply a separate database.

## Transaction behavior

Worker B performs the snapshot persistence as a transaction. It resolves the instrument, inserts the snapshot, flushes to obtain the snapshot primary key, inserts the associated levels, and commits. If the transaction fails, the related writes should roll back together.

## Migrations

Alembic configuration is at the repository root in `alembic.ini`. Migration scripts are stored in `infra/migrations/versions/`.

The migration history currently includes:

- `e885e31524e3_create_order_book_tables.py` — creates the initial market-data tables.
- `7ae129f62b26_rename_order_book_snapshots_to_rtds.py` — renames the snapshots table to `RTDS`.

Apply Alembic migrations using the project's configured environment and migration command. The database host and port depend on where the command runs:

| Execution location | MySQL host | MySQL port |
|---|---|---|
| Local process on the host | `127.0.0.1` | `6206` |
| Application container | `mysql` | `3306` |

The local `.env` values may therefore need to point to the host-mapped port when running Alembic from the host, while container services must use the Compose service name and internal port. Avoid changing the committed example configuration to contain real credentials.

## Django user table

Django's custom user model is `accounts.User`, configured through `AUTH_USER_MODEL`. It extends `AbstractUser` and includes a unique email, optional photo, `created_at`, and `updated_at` fields in addition to inherited Django user fields.

FastAPI reads selected columns from this table. Django remains responsible for creating and migrating it.
