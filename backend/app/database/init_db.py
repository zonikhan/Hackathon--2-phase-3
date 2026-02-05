from sqlmodel import SQLModel
from app.database import engine
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
import threading
import sys
import urllib.parse

def create_db_and_tables():
    """
    Creates database tables based on SQLModel definitions.
    This function should be called on application startup.
    Uses sync engine to avoid asyncio issues in threads.
    """
    # Create a sync engine for table creation
    from sqlalchemy import create_engine as sync_create_engine
    from app.config import settings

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

    # Create all tables based on the models
    SQLModel.metadata.create_all(sync_engine)