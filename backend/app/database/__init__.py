from sqlmodel import Session
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from app.config import settings
import urllib.parse

# Create the async database engine for NeonDB with proper connection pooling
# Ensure the URL uses the asyncpg driver
processed_url = settings.database_url

# Handle NeonDB SSL configuration properly by parsing and modifying the URL
parsed_url = urllib.parse.urlparse(processed_url)

# Remove sslmode from query params since asyncpg handles SSL differently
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

if not processed_url.startswith('postgresql+asyncpg'):
    if processed_url.startswith('postgresql://'):
        processed_url = processed_url.replace('postgresql://', 'postgresql+asyncpg://', 1)
    elif processed_url.startswith('postgres://'):
        processed_url = processed_url.replace('postgres://', 'postgresql+asyncpg://', 1)

# For NeonDB with asyncpg, SSL is handled automatically
# Add asyncpg-specific parameters for NeonDB
engine = create_async_engine(
    processed_url,
    echo=False,  # Set to True for debugging SQL queries
    pool_pre_ping=True,  # Verify connections before use
    pool_recycle=300,    # Recycle connections every 5 minutes
    pool_size=5,         # Number of connection pools
    max_overflow=10,     # Maximum overflow connections
    connect_args={
        "server_settings": {
            "application_name": "todo-app",
        },
        # asyncpg will automatically use SSL for NeonDB
    }
)

# Flag to track if schema sync has been performed
_schema_sync_completed = False

async def _sync_schema_once():
    global _schema_sync_completed
    if not _schema_sync_completed:
        from app.database.schema_sync import sync_database_schema
        sync_database_schema()
        _schema_sync_completed = True

async def get_session():
    # Sync schema on first access to avoid startup blocking
    await _sync_schema_once()
    async with AsyncSession(engine) as session:
        yield session