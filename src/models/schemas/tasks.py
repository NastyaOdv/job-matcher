from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel


class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class Task(BaseModel):
    id: int
    status: TaskStatus
    cv_id: int
    result: Optional[dict]
    best_choice_id: Optional[int]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]


    class Config:
        from_attributes = True