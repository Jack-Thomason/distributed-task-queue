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