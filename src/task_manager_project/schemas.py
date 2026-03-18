from pydantic import BaseModel, Field
from typing import Optional

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1)
    owner: str = Field(..., min_length=1)
    description: Optional[str] = ""

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    owner: Optional[str] = None
    description: Optional[str] = None

class StatusUpdate(BaseModel):
    new_status: str

class TaskResponse(TaskBase):
    id: int
    status: str
    created_at: float
    updated_at: float

    class Config:
        from_attributes = True