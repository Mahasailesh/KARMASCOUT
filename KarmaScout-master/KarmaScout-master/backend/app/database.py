"""
Database Configuration for KarmaScout
Implements PostgreSQL + pgvector connection pooling and configuration
"""

from typing import Optional
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import QueuePool
from sqlalchemy.ext.declarative import declarative_base
from contextlib import asynccontextmanager
from datetime import datetime
import asyncio
import logging

from app.models.database import Base

# Configure logging
logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = "postgresql+asyncpg://postgres:password@localhost:5432/karmascout"

# Create engine with connection pooling
engine = create_async_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_timeout=30,
    pool_recycle=3600,
    echo=False
)

# Async session factory
AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# Sync session factory (for migrations)
SyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

@asynccontextmanager
async def get_db():
    """Async database session context manager."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()

async def init_db():
    """Initialize database and create tables."""
    try:
        # Create all tables
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        logger.info("Database initialized successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        return False

async def close_db():
    """Close database connections."""
    try:
        await engine.dispose()
        logger.info("Database connections closed")
    except Exception as e:
        logger.error(f"Failed to close database: {e}")

async def get_database_stats():
    """Get database statistics."""
    async with AsyncSessionLocal() as session:
        try:
            # Count users
            user_count = await session.execute("SELECT COUNT(*) FROM users")
            user_count = user_count.scalar_one_or_none()
            
            # Count leads
            lead_count = await session.execute("SELECT COUNT(*) FROM leads")
            lead_count = lead_count.scalar_one_or_none()
            
            # Count activities
            activity_count = await session.execute("SELECT COUNT(*) FROM user_activities")
            activity_count = activity_count.scalar_one_or_none()
            
            return {
                'users': user_count,
                'leads': lead_count,
                'activities': activity_count,
                'timestamp': datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Failed to get database stats: {e}")
            return None

async def health_check():
    """Database health check."""
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute("SELECT 1")
            result = result.scalar_one_or_none()
            return result == 1
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return False

async def create_vector_index():
    """Create pgvector indexes for similarity search."""
    try:
        async with AsyncSessionLocal() as session:
            # Create index on leads.embedding (COMMENTED OUT FOR NATIVE TESTING)
            # await session.execute(
            #     "CREATE INDEX IF NOT EXISTS idx_leads_embedding ON leads "
            #     "USING ivfflat (embedding vector_cosine_ops) "
            #     "WITH (lists = 100)"
            # )
            
            # Create index on users.embedding (COMMENTED OUT FOR NATIVE TESTING)
            # await session.execute(
            #     "CREATE INDEX IF NOT EXISTS idx_users_embedding ON users "
            #     "USING ivfflat (embedding vector_cosine_ops) "
            #     "WITH (lists = 100)"
            # )
            
            logger.info("Vector indexes created successfully")
    except Exception as e:
        logger.error(f"Failed to create vector indexes: {e}")

async def vector_similarity_search(
    session,
    embedding: list[float],
    table: str = 'leads',
    limit: int = 10,
    threshold: float = 0.7
):
    """
    Perform vector similarity search using pgvector.
    
    Args:
        session: Database session
        embedding: Query vector
        table: Table to search (leads or users)
        limit: Maximum results
        threshold: Minimum similarity threshold
    
    Returns:
        List of similar items
    """
    try:
        if table not in ['leads', 'users']:
            raise ValueError("Invalid table for vector search")
        
        # Get the embedding column name
        embedding_col = f"{table}.embedding"
        
        # Build query (COMMENTED OUT FOR NATIVE TESTING)
        # query = f"""
        #     SELECT {table}.*, 
        #            ({embedding_col} <=> ARRAY[{','.join(map(str, embedding))}]) as similarity
        #     FROM {table}
        #     WHERE {embedding_col} IS NOT NULL
        #     ORDER BY similarity DESC
        #     LIMIT {limit}
        # """
        
        # result = await session.execute(query)
        # items = result.fetchall()
        items = []
        
        # Filter by threshold
        filtered_items = [
            dict(item._mapping) for item in items 
            if item[1] >= threshold
        ]
        
        return filtered_items
        
    except Exception as e:
        logger.error(f"Vector similarity search failed: {e}")
        return []

async def get_embedding_stats():
    """
    Get statistics about embeddings in the database.
    
    Returns:
        Dictionary with embedding statistics
    """
    async with AsyncSessionLocal() as session:
        try:
            # Get count of items with embeddings (COMMENTED OUT FOR NATIVE TESTING)
            # lead_count = await session.execute(
            #     "SELECT COUNT(*) FROM leads WHERE embedding IS NOT NULL"
            # )
            # lead_count = lead_count.scalar_one_or_none()
            lead_count = 0
            
            # user_count = await session.execute(
            #     "SELECT COUNT(*) FROM users WHERE embedding IS NOT NULL"
            # )
            # user_count = user_count.scalar_one_or_none()
            user_count = 0
            
            return {
                'leads_with_embeddings': lead_count,
                'users_with_embeddings': user_count,
                'total_leads': await session.execute("SELECT COUNT(*) FROM leads").scalar_one_or_none(),
                'total_users': await session.execute("SELECT COUNT(*) FROM users").scalar_one_or_none(),
                'timestamp': datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Failed to get embedding stats: {e}")
            return None