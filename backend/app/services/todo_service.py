from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models.todo import Todo, TodoCreate, TodoUpdate
from app.models.user import User
from typing import List, Optional
import uuid
from fastapi import HTTPException, status
from datetime import datetime, timezone


def make_naive(dt):
    """
    Convert timezone-aware datetime to timezone-naive for PostgreSQL compatibility.
    """
    if dt is not None and hasattr(dt, 'tzinfo') and dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt

class TodoService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_todo(self, todo: TodoCreate, user_id: uuid.UUID) -> Todo:
        """
        Creates a new todo for the specified user.
        Validates that the user exists and assigns the todo to the user.
        """
        # Verify user exists
        user = await self.session.get(User, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Create the todo with the user_id
        todo_dict = todo.model_dump()

        # Convert any timezone-aware datetimes to timezone-naive for PostgreSQL compatibility
        if 'due_date' in todo_dict and todo_dict['due_date'] is not None:
            todo_dict['due_date'] = make_naive(todo_dict['due_date'])

        db_todo = Todo(**todo_dict, user_id=user_id)
        # Ensure all datetime fields are timezone-naive before committing
        db_todo.due_date = make_naive(db_todo.due_date)
        db_todo.created_at = make_naive(db_todo.created_at)
        db_todo.updated_at = make_naive(db_todo.updated_at)

        self.session.add(db_todo)
        await self.session.commit()
        await self.session.refresh(db_todo)
        return db_todo

    async def get_todo_by_id(self, todo_id: uuid.UUID, user_id: uuid.UUID) -> Todo:
        """
        Retrieves a specific todo by ID for the specified user.
        Ensures user can only access their own todos.
        """
        todo = await self.session.get(Todo, todo_id)
        if not todo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Todo not found"
            )

        # Verify that the todo belongs to the user
        if todo.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: You can only access your own todos"
            )

        return todo

    async def get_todos_by_user(self, user_id: uuid.UUID, offset: int = 0, limit: int = 100) -> List[Todo]:
        """
        Retrieves all todos for the specified user.
        Implements user data isolation.
        """
        statement = select(Todo).where(Todo.user_id == user_id).offset(offset).limit(limit)
        result = await self.session.exec(statement)
        todos = result.all()
        return todos

    async def update_todo(self, todo_id: uuid.UUID, todo_update: TodoUpdate, user_id: uuid.UUID) -> Todo:
        """
        Updates a specific todo for the specified user.
        Validates user ownership before allowing update.
        """
        todo = await self.get_todo_by_id(todo_id, user_id)  # This checks ownership

        # Update only provided fields
        update_data = todo_update.model_dump(exclude_unset=True)

        # Convert any timezone-aware datetimes to timezone-naive for PostgreSQL compatibility
        for field, value in update_data.items():
            if field == 'due_date' and value is not None:
                setattr(todo, field, make_naive(value))
            else:
                setattr(todo, field, value)

        # Update the timestamp
        todo.updated_at = make_naive(datetime.now(timezone.utc))

        self.session.add(todo)
        await self.session.commit()
        await self.session.refresh(todo)
        return todo

    async def delete_todo(self, todo_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        """
        Deletes a specific todo for the specified user.
        Validates user ownership before allowing deletion.
        """
        todo = await self.get_todo_by_id(todo_id, user_id)  # This checks ownership

        self.session.delete(todo)
        await self.session.commit()
        return True