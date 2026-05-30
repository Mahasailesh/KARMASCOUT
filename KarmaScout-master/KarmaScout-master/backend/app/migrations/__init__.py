"""
Database Migrations for KarmaScout
Uses Alembic for database schema migrations
"""

from typing import Optional, List
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool

from app.database import Base
from app.config import settings

# Database URL from settings
DATABASE_URL = settings.DATABASE_URL.replace("+asyncpg", "")

# Create engine
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=3600,
    echo=False
)

# Session factory
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)

# Base class for models is imported from app.database

# Import models to ensure they're registered
from app.models.database import (
    User, Lead, UserSettings, Tag, lead_tags, 
    UserActivity, LeadActivity, DatabaseStats, SystemLog,
    UserRedditOAuth, ActiveMonitor
)

def get_migration_url() -> str:
    """Get migration database URL."""
    return DATABASE_URL

def run_migration_online() -> None:
    """Run migrations online (connect to the database)."""
    # Connect to the database
    connection = engine.connect()
    
    # Run migrations
    try:
        # Create pgvector extension (COMMENTED OUT FOR NATIVE TESTING)
        # connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        # connection.commit()

        # Create tables if they don't exist
        Base.metadata.create_all(engine)
        
        # Create vector indexes (COMMENTED OUT FOR NATIVE TESTING)
        # connection.execute(text(
        #     "CREATE INDEX IF NOT EXISTS idx_leads_embedding ON leads "
        #     "USING ivfflat (embedding vector_cosine_ops) "
        #     "WITH (lists = 100);"
        # ))
        # 
        # connection.execute(text(
        #     "CREATE INDEX IF NOT EXISTS idx_users_embedding ON users "
        #     "USING ivfflat (embedding vector_cosine_ops) "
        #     "WITH (lists = 100);"
        # ))
        # connection.commit()
        
        print("Migration completed successfully")
        
    except Exception as e:
        print(f"Migration failed: {e}")
        raise
    finally:
        connection.close()

def run_migration_offline() -> None:
    """Run migrations offline (without connecting to the database)."""
    print("Running migrations offline...")
    try:
        # Create tables
        Base.metadata.create_all(engine)
        print("Tables created successfully")
    except Exception as e:
        print(f"Migration failed: {e}")
        raise

def create_initial_data() -> None:
    """Create initial data after migration."""
    try:
        session = SessionLocal()
        
        # Create default tags
        default_tags = [
            {"name": "AI/ML", "color": "#FF6B6B"},
            {"name": "Technology", "color": "#4ECDC4"},
            {"name": "Programming", "color": "#45B7D1"},
            {"name": "Startup", "color": "#96CEB4"},
            {"name": "Data Science", "color": "#FFEAA7"}
        ]
        
        for tag_data in default_tags:
            tag = session.execute(
                text("SELECT * FROM tags WHERE name = :name"),
                {"name": tag_data["name"]}
            ).fetchone()
            
            if not tag:
                session.execute(
                    text("INSERT INTO tags (id, name, color, created_at, updated_at) "
                    "VALUES (gen_random_uuid(), :name, :color, NOW(), NOW())"),
                    tag_data
                )
        
        session.commit()
        print("Initial data created successfully")
        
    except Exception as e:
        print(f"Failed to create initial data: {e}")
        raise
    finally:
        session.close()

def upgrade() -> None:
    """Upgrade database to latest version."""
    run_migration_online()
    create_initial_data()

def downgrade() -> None:
    """Downgrade database (drop all tables)."""
    try:
        Base.metadata.drop_all(engine)
        print("All tables dropped successfully")
    except Exception as e:
        print(f"Downgrade failed: {e}")
        raise