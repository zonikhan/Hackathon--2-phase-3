from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
import uuid
from datetime import datetime, timezone
import enum

if TYPE_CHECKING:
    from app.models.user import User

class TodoStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

class Priority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class TodoBase(SQLModel):
    title: str
    description: Optional[str] = None
    status: TodoStatus = TodoStatus.PENDING
    priority: Optional[Priority] = Priority.MEDIUM
    due_date: Optional[datetime] = None
    category: Optional[str] = None
    user_id: uuid.UUID = Field(foreign_key="user.id")

class Todo(TodoBase, table=True):
    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # Relationship to User
    user: "User" = Relationship(back_populates="todos")

class TodoCreate(SQLModel):
    title: str
    description: Optional[str] = None
    status: TodoStatus = TodoStatus.PENDING
    priority: Optional[Priority] = Priority.MEDIUM
    due_date: Optional[datetime] = None
    category: Optional[str] = None

class TodoUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TodoStatus] = None
    priority: Optional[Priority] = None
    due_date: Optional[datetime] = None
    category: Optional[str] = None

class TodoRead(TodoBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime