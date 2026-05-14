from redis import Redis

from app.config import settings

QUEUE_NAME = "jobs:ready"

redis_client = Redis.from_url(settings.redis_url, decode_responses=True)

def enqueue_job(job_id: str) -> None:
    redis_client.rpush(QUEUE_NAME, job_id)



def dequeue_job(timeout: int = 5) -> str | None:
    item = redis_client.blpop(QUEUE_NAME, timeout=timeout)
    if item is None:
        return None
    _, job_id = item
    return job_id
