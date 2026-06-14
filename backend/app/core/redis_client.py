import redis as redis_lib

from .config import settings

_client: redis_lib.Redis | None = None


def get_redis() -> redis_lib.Redis | None:
    global _client
    if _client is None:
        try:
            _client = redis_lib.from_url(
                settings.REDIS_URL,
                decode_responses=True,
                socket_connect_timeout=1,
            )
            _client.ping()
        except Exception:
            _client = None
    return _client


def invalidate_plan_metrics(plan_id: int) -> None:
    r = get_redis()
    if r:
        try:
            r.delete(f"plan:{plan_id}:metrics")
        except Exception:
            pass