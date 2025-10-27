from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum
import uuid


class TaskPriority(str, Enum):
    """Task priority levels"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"  # Not yet analyzed by AI


class TaskStatus(str, Enum):
    """Task completion status"""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskBase(BaseModel):
    """Base task fields shared across schemas"""
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=1000, description="Detailed description")
    tags: List[str] = Field(default_factory=list, description="List of tags for organization")


class TaskCreate(TaskBase):
    """Schema for creating a new task"""
    # Inherits: title, description, tags
    # No ID or timestamps - those are generated server-side
    pass


class TaskUpdate(BaseModel):
    """Schema for updating an existing task - all fields optional"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    tags: Optional[List[str]] = None
    priority: Optional[TaskPriority] = None
    status: Optional[TaskStatus] = None


class Task(TaskBase):
    """Complete task model with all fields"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique task ID")
    priority: TaskPriority = Field(default=TaskPriority.NONE, description="AI-assigned priority")
    status: TaskStatus = Field(default=TaskStatus.TODO, description="Task status")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")
    ai_analyzed: bool = Field(default=False, description="Whether AI has analyzed this task")
    ai_reason: Optional[str] = Field(None, max_length=500, description="AI's reasoning for priority")

    class Config:
        """Pydantic configuration"""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        use_enum_values = True  # Store enum values as strings in JSON
