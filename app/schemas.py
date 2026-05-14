from datetime import datetime, UTC
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

class SleepPayload(BaseModel):
    duration_seconds: int = Field(gt=0, le=60)
    failure_probability: float = Field(ge=0.0, le=1.0)

class JobCreate(BaseModel):
    job_type: Literal["sleep"]
    payload: SleepPayload
    max_attempts: int = Field(default=3, ge=1, le=10)

class JobResponse(BaseModel):
    id: UUID
    job_type: str
    status: str
    attempt_count: int
    max_attempts: int
    result: dict | None
    error_message: str | None
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None

    model_config = {"from_attributes": True}



