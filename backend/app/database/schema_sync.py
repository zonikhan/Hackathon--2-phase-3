"""
Database schema synchronization module to ensure tables match current models.
This addresses the issue where columns like 'priority' may be missing from existing tables.
"""
from sqlmodel import SQLModel, select
from app.database import engine
from app.config import settings
from sqlalchemy import create_engine as sync_create_engine, text, inspect
import urllib.parse
from app.models.todo import Todo
from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import Message


def sync_database_schema():
    """
    Synchronize the database schema with current model definitions.
    This ensures all required columns exist in the database tables.
    """
    # Parse the URL to handle sslmode parameter properly for sync connection
    parsed_url = urllib.parse.urlparse(settings.database_url)

    # Remove sslmode from query params for sync engine
    query_params = urllib.parse.parse_qs(parsed_url.query, keep_blank_values=True)
    query_params.pop('sslmode', None)  # Remove sslmode parameter

    # Rebuild the query string without sslmode
    new_query = urllib.parse.urlencode(query_params, doseq=True)
    processed_url = urllib.parse.urlunparse((
        parsed_url.scheme,
        parsed_url.netloc,
        parsed_url.path,
        parsed_url.params,
        new_query,
        parsed_url.fragment
    ))

    # Convert the async URL to sync by replacing postgresql+asyncpg:// with postgresql://
    sync_url = processed_url.replace('postgresql+asyncpg://', 'postgresql://')

    sync_engine = sync_create_engine(sync_url)

    # Get the inspector to check current schema
    insp = inspect(sync_engine)

    # Check if Todo table exists and get its columns
    todo_table_exists = 'todo' in insp.get_table_names()
    if todo_table_exists:
        todo_columns = insp.get_columns('todo')
        todo_column_names = [col['name'] for col in todo_columns]
    else:
        todo_column_names = []  # Empty list if table doesn't exist

    # Check for missing columns in Todo table
    required_todo_columns = [
        'id', 'title', 'description', 'status', 'priority',
        'due_date', 'category', 'user_id', 'created_at', 'updated_at'
    ]

    missing_columns = []
    for col in required_todo_columns:
        if col not in todo_column_names:
            missing_columns.append(col)

    # If there are missing columns, add them to the table
    if missing_columns:
        with sync_engine.connect() as conn:
            for col in missing_columns:
                if col == 'priority':
                    # Add priority column with default value
                    conn.execute(text("ALTER TABLE todo ADD COLUMN IF NOT EXISTS priority VARCHAR DEFAULT 'medium';"))
                elif col == 'due_date':
                    conn.execute(text("ALTER TABLE todo ADD COLUMN IF NOT EXISTS due_date TIMESTAMP;"))
                elif col == 'category':
                    conn.execute(text("ALTER TABLE todo ADD COLUMN IF NOT EXISTS category VARCHAR;"))
                elif col in ['title', 'description', 'status']:
                    conn.execute(text(f"ALTER TABLE todo ADD COLUMN IF NOT EXISTS {col} VARCHAR;"))
                elif col == 'user_id':
                    conn.execute(text("ALTER TABLE todo ADD COLUMN IF NOT EXISTS user_id UUID;"))
                elif col in ['created_at', 'updated_at']:
                    conn.execute(text(f"ALTER TABLE todo ADD COLUMN IF NOT EXISTS {col} TIMESTAMP DEFAULT NOW();"))

            conn.commit()

    # Create all tables to ensure everything is up to date
    SQLModel.metadata.create_all(sync_engine)