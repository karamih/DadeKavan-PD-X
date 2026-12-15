# Workers and market-data pipeline

## Overview

The data pipeline has two independently running workers:

- **Worker A** obtains order-book data from TSETMC and publishes normalized events.
- **Worker B** consumes those events and persists them in MySQL.

Redis Pub/Sub is the boundary between the workers.

## Worker A — collection and publication

Worker A is organized around adapters, ports, services, constants, and orchestration.

### Responsibilities

1. Resolve the configured instruments and maintain the instrument registry.
2. Fetch order-book data from the TSETMC endpoints through the HTTP client adapter.
3. Normalize provider-specific response fields into the shared order-book schema.
4. Publish an event to the configured Redis channel.
5. Repeat the collection cycle at the configured 0.35-second interval.

The implementation was designed to fetch data for at least ten configured assets. Instrument definitions and provider endpoint constants are kept under `workers/worker_a/constants/` rather than scattered throughout the orchestration code.

### Normalization

The TSETMC BestLimits response is normalized into a stable internal order-book-level representation. The provider fields discussed during implementation map as follows:

| Provider field | Internal field |
|---|---|
| `number` | `level` |
| `qTitMeDem` | `buy_volume` |
| `zOrdMeDem` | `buy_orders` |
| `pMeDem` | `buy_price` |
| `pMeOf` | `sell_price` |
| `zOrdMeOf` | `sell_orders` |
| `qTitMeOf` | `sell_volume` |

The provider response currently supplies five order-book levels. The normalized contract avoids making downstream persistence logic depend directly on TSETMC's field names.

### Published event

The event envelope includes:

- `event_type`
- `schema_version`
- the normalized snapshot payload

The event schema is shared under `workers/core/schema/`. Worker A is responsible for producing a valid event; Worker B is responsible for consuming and processing it.

## Redis transport

The workers use the Redis Pub/Sub channel configured for this assignment (`DadeKavan-PD-X`). Redis connection configuration and client support are centralized under `workers/core/config/` and `workers/core/redis/`.

Pub/Sub decouples the producer and consumer, but it does not provide durable storage or automatic replay. MySQL persistence is performed by Worker B after it receives an event.

## Worker B — consumption and persistence

Worker B subscribes to the Redis channel, receives event messages, processes the event contract, and delegates database operations to its repository.

Its module responsibilities are:

- `adapters/redis_subscriber.py`: Redis subscription and message reception.
- `services/event_processor.py`: event-level processing and coordination.
- `repositories/order_book_repository.py`: persistence of instruments, snapshots, and levels.
- `main.py`: startup and lifecycle of the consumer.

### Persistence flow

For a received snapshot, the persistence workflow maintains the relational structure:

1. Upsert or otherwise resolve the instrument record using its instrument code.
2. Insert an order-book snapshot associated with that instrument.
3. Flush the snapshot so its database ID is available.
4. Insert the snapshot's order-book levels using that snapshot ID.
5. Commit the unit of work transactionally.

The database relationships are:

```text
Instrument (1) -------- (many) RTDS snapshot (1) -------- (many) Order-book level
```

The snapshot and its levels are persisted within a transaction so a partially written snapshot is not treated as a complete successful write.

## Timestamp handling

The implementation stores timestamps in MySQL `DATETIME` columns. Since MySQL `DATETIME` does not retain timezone metadata, the repository normalizes aware timestamps to UTC and stores them as naive UTC values. API serialization and comparisons should consistently interpret these stored values as UTC.

## Operational notes

- Worker A and Worker B are separate Compose application services.
- The shared Python build configuration is defined in `infra/Dockerfile` and referenced by the Compose service definitions.
- Use the Makefile targets in `infra/Makefile` for the supported worker build/start/stop/log workflows.
- Check both worker logs when diagnosing missing snapshots: Worker A logs indicate collection/publication; Worker B logs indicate subscription, event processing, and persistence.
