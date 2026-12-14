from redis.asyncio import Redis


def create_redis_client(
    host: str, port: int, password: str, max_connections: int = 10
) -> Redis:
    return Redis(
        host=host,
        port=port,
        password=password,
        decode_responses=True,
        max_connections=max_connections,
        socket_connect_timeout=5,
        health_check_interval=30,
    )
