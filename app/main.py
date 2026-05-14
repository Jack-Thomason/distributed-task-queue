from datetime import datetime, UTC

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from app.db import Base, engine, get_db
from app.models import Job
from app.queue import enqueue_job
from app.schemas import JobCreate, JobResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Task Queue")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/jobs", response_model=JobResponse)
def create_job(job_in: JobCreate, db: Session = Depends(get_db)):
    job = Job(
        job_type=job_in.job_type,
        payload=job_in.payload.model_dump(),
        status="queued",
        attempt_count=0,
        max_attempts=job_in.max_attempts
        )
    db.add(job)
    db.commit()
    db.refresh(job)

    enqueue_job(str(job.id))
    return job

@app.get("/job/{job_id}", response_model=JobResponse)
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@app.get("/jobs", response_model=list[JobResponse])
def list_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Job).order_by(Job.created_at.desc()).limit(20).all()
    return jobs