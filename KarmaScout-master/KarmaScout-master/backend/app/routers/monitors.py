from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import uuid

from app.database import get_db
from app.models.database import ActiveMonitor
from pydantic import BaseModel

router = APIRouter(prefix="/monitors", tags=["monitors"])

class MonitorCreate(BaseModel):
    subreddit: str
    interval_seconds: int = 300

@router.get("/")
async def get_monitors(session: AsyncSession = Depends(get_db)):
    """Get all active monitors."""
    result = await session.execute(select(ActiveMonitor))
    return result.scalars().all()

@router.post("/")
async def create_monitor(monitor: MonitorCreate, session: AsyncSession = Depends(get_db)):
    """Create a new subreddit monitor."""
    # Check if already exists
    query = await session.execute(select(ActiveMonitor).where(ActiveMonitor.subreddit == monitor.subreddit))
    if query.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Monitor for this subreddit already exists")
        
    db_monitor = ActiveMonitor(
        id=uuid.uuid4(),
        subreddit=monitor.subreddit,
        interval_seconds=monitor.interval_seconds
    )
    session.add(db_monitor)
    await session.commit()
    return db_monitor

@router.delete("/{id}")
async def delete_monitor(id: uuid.UUID, session: AsyncSession = Depends(get_db)):
    """Delete a monitor."""
    db_monitor = await session.get(ActiveMonitor, id)
    if not db_monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")
        
    await session.delete(db_monitor)
    await session.commit()
    return {"status": "deleted"}
