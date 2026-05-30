"""
KarmaScout Backend - FastAPI Entry Point
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import leads, auth

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.services.reddit_poller import process_reddit_leads
from app.database import AsyncSessionLocal
from app.models.database import ActiveMonitor
from sqlalchemy import select

scheduler = AsyncIOScheduler()

async def run_reddit_pollers():
    """Fetches all active subreddits from DB and queues their polling tasks."""
    print("Executing scheduled Reddit RSS poller...")
    async with AsyncSessionLocal() as session:
        query = await session.execute(select(ActiveMonitor))
        monitors = query.scalars().all()
        for monitor in monitors:
            import asyncio
            asyncio.create_task(process_reddit_leads(monitor.subreddit, str(monitor.id)))

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup/shutdown."""
    print("KarmaScout Backend starting...")
    
    # Start APScheduler for RSS polling every 5 minutes
    scheduler.add_job(run_reddit_pollers, 'interval', minutes=5)
    scheduler.start()
    
    yield
    
    print("KarmaScout Backend shutting down...")
    scheduler.shutdown()


app = FastAPI(
    title="KarmaScout API",
    description="Community Intelligence & Engagement Platform API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api")
app.include_router(leads.router, prefix="/api")
app.include_router(monitors.router, prefix="/api")


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """Silence favicon 404 errors."""
    return ""


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "ok", "service": "KarmaScout API", "version": "1.0.0"}


@app.get("/health")
async def health():
    """Detailed health check."""
    return {
        "status": "healthy",
        "checks": {
            "api": "ok",
            # TODO: Add Supabase connection check
            # TODO: Add AI provider check
        }
    }
