# Task Queue Autoscaling Simulator

A lightweight distributed task queue built with **FastAPI**, **PostgreSQL**, **Redis**, and a background **worker** process.

This project is designed as a portfolio piece for backend / distributed systems roles. It demonstrates asynchronous job processing, durable job state, retry handling, and the foundations for modelling worker-scaling policies under variable load.

## Overview

Instead of doing long-running work inside an HTTP request, this system accepts a job through an API, stores it durably, places it onto a queue, and lets a worker process it in the background.

Current MVP flow:

1. Client submits a job with `POST /jobs`
2. API stores job metadata in PostgreSQL
3. API pushes the job ID into Redis
4. Worker pulls the job from Redis
5. Worker executes the job
6. Job is marked as succeeded or dead-lettered after repeated failure
7. Client checks status with `GET /jobs/{job_id}`

The current job type is a simple `sleep` job with configurable duration and failure probability. This keeps the business logic simple so the project can focus on systems behaviour.

## Why this project?

This project exists to demonstrate understanding of:

- asynchronous job execution
- queue-based architectures
- durable state management
- worker / API separation
- retry and failure handling
- containerised local development with Docker Compose

Planned extensions include retry backoff, scheduled retries, richer observability, and an offline simulator for comparing autoscaling policies.

## Architecture

```text
Client
  |
  v
FastAPI API
  | \
  |  \--> PostgreSQL (job metadata, status, results)
  |
  \----> Redis (ready queue of job IDs)

Worker
  |
  |--> pulls job ID from Redis
  |--> loads job from PostgreSQL
  |--> executes work
  |--> updates final job state

```
## Tech Stack
- Python 3.12
- FastAPI
- SQLAlchemy
- PostgreSQL
- Redis
- Docker Compose

## Current Features
- POST /jobs to submit a job
- GET /jobs/{job_id} to inspect job state
- background worker process
- PostgreSQL-backed durable job metadata
- Redis-backed ready queue
- configurable failure probability for testing retries/failures
- Docker-based local development

## Running locally

### Requirements
- Docker Compose
- Docker Desktop

### Start the system
```bash
docker compose up --build
```
If you want to reset the database and containers completely:
```bash
docker compose down -v
docker compose up --build
```

## API

### Health check
```http
GET /health
```
Response:
```JSON
{
    "status": "ok"
}
```
### Create job
```http
POST /job
Content-Type: application/json
```
Example request:
```JSON
{
    "job_type": "sleep",
    "payload": {
        "duration_seconds": 5,
        "failure_probability": 0.2
    },
    "max_attempts": 3
}
```
Example response:
```JSON
{
  "id": "371a6686-3660-45d4-8d14-fc636e558ffa",
  "job_type": "sleep",
  "status": "queued",
  "attempt_count": 0,
  "max_attempts": 3,
  "result": null,
  "error_message": null,
  "created_at": "2026-05-14T09:00:00",
  "started_at": null,
  "finished_at": null
}
```

### Get job status
```http
GET /jobs/{job_id}
```

Possible states currently include:
- ```queued```
- ```running```
- ```succeeded```
- ```dead_lettered```

## Example usage
Create a job:
```bash
curl -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "job_type": "sleep",
    "payload": {
      "duration_seconds": 5,
      "failure_probability": 0.2
    },
    "max_attempts": 3
  }'
```
Check a job:
```bash
curl http://localhost:8000/jobs/<JOB_ID>
```
You can also use the built-in FastAPI docs:
```http
http://localhost:8000/docs
```

## Job lifecycle
A job typically moves through the following states: 
```text
queued -> running -> succeeded
                \-> dead_lettered
```
If a job fails and still has attempts remaining, it is re-enqueued. The current implementation retrieds immediately; delayed retyr scheduling is planned next.

## Design notes

### Why Redis and PostgreSQL?
Redis is used as a lightweight ready queue for fast dispatch.

PostgreSQL is the durable source of truth for:
- ojb metadata
- status
- retyr counts
- timestamps
- results/errors

This separation reflects a common system pattern:
- queue for fast dispatch
- database for durable state

### Why a fake ```sleep``` job?
The point of this project is the queuing and worker orchestration, not domain-specific business logic.
A simple controllable job type makes it easier to test:
- latency
- failures
- retries
- worker behaviour under load

## Roadmap
Planned next steps:
- GET /jobs endpoint for listing recent jobs
- retry backoff with ```retry_scheduled```
- dead-letter queue improvements
- worker lease / crash recovery
- metrics and dashboarding
- load generator
- autoscaling simulator comparing vs threshold-based worker policies
- experiment report with latency / utilisation tradeoffs
