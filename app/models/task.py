from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime

class TaskBase(BaseModel):
    """Base task model with common fields"""
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=2000, description="Task description")
    status: str = Field(default="todo", description="Task status")
    priority: int = Field(default=3, ge=1, le=5, description="Priority (1-5)")
    
    @field_validator('status')  # Changed from @validator
    @classmethod
    def validate_status(cls, v):
        """Ensure status is one of the allowed values"""
        allowed_statuses = ['todo', 'in_progress', 'done']
        if v not in allowed_statuses:
            raise ValueError(f'Status must be one of: {", ".join(allowed_statuses)}')
        return v

class TaskCreate(TaskBase):
    """Model for creating a new task"""
    pass

class TaskUpdate(BaseModel):
    """Model for updating a task (all fields optional)"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[str] = None
    priority: Optional[int] = Field(None, ge=1, le=5)
    
    @field_validator('status')  # Changed from @validator
    @classmethod
    def validate_status(cls, v):
        if v is not None:
            allowed_statuses = ['todo', 'in_progress', 'done']
            if v not in allowed_statuses:
                raise ValueError(f'Status must be one of: {", ".join(allowed_statuses)}')
        return v

class TaskResponse(TaskBase):
    """Model for task responses (includes database fields)"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}  # Changed from class Config

class TaskList(BaseModel):
    """Model for paginated task list"""
    tasks: list[TaskResponse]
    total: int
    page: int
    page_size: int
    total_pages: int