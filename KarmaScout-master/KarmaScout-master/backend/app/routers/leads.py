"""API routes for leads management."""

from fastapi import APIRouter, HTTPException
from typing import Literal
from uuid import UUID

from ..models.schemas import Lead as LeadSchema, LeadUpdate
from ..models.database import Lead as LeadModel
from ..database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

router = APIRouter(prefix="/leads", tags=["leads"])


@router.get("/", response_model=list[LeadSchema])
async def get_leads(
    status: Literal["active", "archived", "spam"] | None = "active",
    limit: int = 50,
    session: AsyncSession = Depends(get_db)
):
    """Get all leads from PostgreSQL, optionally filtered by status."""
    from sqlalchemy import select
    query = select(LeadModel)
    
    if status:
        query = query.where(LeadModel.status == status)
    
    query = query.order_by(LeadModel.created_at.desc()).limit(limit)
    
    result = await session.execute(query)
    leads_list = result.scalars().all()
    return leads_list


@router.get("/{lead_id}", response_model=LeadSchema)
async def get_lead(lead_id: UUID, session: AsyncSession = Depends(get_db)):
    """Get a specific lead by ID from PostgreSQL."""
    lead = await session.get(LeadModel, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.patch("/{lead_id}", response_model=LeadSchema)
async def update_lead_status(lead_id: UUID, status: str, session: AsyncSession = Depends(get_db)):
    """Update lead status (e.g., archive)."""
    lead = await session.get(LeadModel, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    lead.status = status
    await session.commit()
    return lead


@router.get("/{lead_id}/deep-link")
async def get_deep_link(lead_id: UUID) -> dict:
    """Get Reddit deep link for a lead."""
    # TODO: Fetch lead and construct deep link
    # Format: https://www.reddit.com/r/{subreddit}/comments/{reddit_id}
    raise HTTPException(status_code=404, detail="Lead not found")
