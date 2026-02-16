from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy import text
from sqlalchemy.engine import make_url
from app.config import settings

# Database Configuration
# This reads from DATABASE_URL in .env or config.py
database_url = settings.DATABASE_URL
connect_args = {}

# SQLite specific settings: check_same_thread=False is needed for SQLite
if "sqlite" in database_url:
    connect_args = {"check_same_thread": False}

# Auto-create database for MySQL
if "mysql" in database_url:
    try:
        url_obj = make_url(database_url)
        db_name = url_obj.database
        
        # Create temp url without db
        # For SQLAlchemy 1.4+, use set(database=None)
        # For older versions, use _replace(database=None)
        if hasattr(url_obj, "set"):
             temp_url = url_obj.set(database="")
        else:
             temp_url = url_obj._replace(database="")
        
        # Connect to server (no DB selected)
        temp_engine = create_engine(temp_url)
        
        # Create DB
        # MySQL doesn't support transactional DDL inside a transaction block usually, 
        # so we need autocommit or specific execution.
        # But 'CREATE DATABASE' is DDL.
        with temp_engine.connect() as conn:
            # Commit any open transaction (though none should exist) just in case
            if hasattr(conn, "execution_options"):
                 conn = conn.execution_options(isolation_level="AUTOCOMMIT")
            
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
            print(f"[DB] Database '{db_name}' ensured.")
            
        temp_engine.dispose()
    except Exception as e:
        print(f"[DB] Warning: Could not auto-create database '{db_name}'. Ensure it exists. Error: {e}")

# Create Engine
engine = create_engine(database_url, connect_args=connect_args)

def get_session():
    """Dependency for getting DB session."""
    with Session(engine) as session:
        yield session

def init_db():
    """Initialize DB tables."""
    SQLModel.metadata.create_all(engine)
