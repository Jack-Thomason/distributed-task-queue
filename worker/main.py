import random
import time
from datetime import datetime, UTC

from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Job
from app.queue import dequeue_job

def run_sleep_job(payload: dict) -> dict:
    duration = payload["duration_seconds"]
    failure_probability = payload["failure_probability"]

    time.sleep(duration)

    if random.random() < failure_probability:
        raise RuntimeError("simulated failure")
    
    return {"message": "completed", "duration_seconds": duration}

def process_job(job_id: str):
    db: Session = SessionLocal()
    try:
        job = db.get(Job, job_id)
        if job is None:
            return
        if job.status not in {"queued", "retry_scheduled"}:
            return
        
        job.status = "running"
        job.attempt_count += 1
        job.started_at = job.started_at or datetime.now(UTC)
        job.error_message = None

        try:
            result = run_sleep_job(job.payload)
            job.status = "succeeded"
            job.result = result
            job.finished_at = datetime.now(UTC)
            db.commit()

        except Exception as exc:
            if job.attempt_count < job.max_attempts:
                job.status = "queued"
                job.error_message = str(exc)
                db.commit()
                from app.queue import enqueue_job
                enqueue_job(str(job.id))

            else:
                job.status = "dead_lettered"
                job.error_message = str(exc)
                job.finished_at = datetime.now(UTC)
                db.commit()
    finally:
        db.close()

def main():
    while True:
        job_id = dequeue_job(timeout=5)
        if job_id is None:
            continue
        process_job(job_id)

if __name__ == "__main__":
    main()