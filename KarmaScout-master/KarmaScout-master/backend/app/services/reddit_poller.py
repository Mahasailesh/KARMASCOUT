import asyncio
import feedparser
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
import uuid

from app.config import settings
from app.utils.reddit_api import fetch_reddit_json
from app.models.schemas import LeadCreate
from app.database import AsyncSessionLocal
from app.models.database import ActiveMonitor

logger = logging.getLogger(__name__)

async def fetch_subreddit_rss(subreddit: str) -> List[Dict[str, Any]]:
    """
    Fetches the latest RSS feed for a given subreddit.
    This does NOT use the Reddit OAuth rate-limited API to act as a discovery engine.
    """
    url = f"https://www.reddit.com/r/{subreddit}/new.rss"
    logger.info(f"Polling RSS: {url}")
    
    # We run feedparser in a threadpool as it's blocking
    feed = await asyncio.to_thread(feedparser.parse, url)
    
    entries = []
    if feed.status in [200, 301, 302]: # Success or redirect
        for entry in feed.entries:
            # Extract basic data. RSS doesn't give us everything, but it gives us the pointer
            reddit_id = entry.id.split('_')[-1] if 'id' in entry else None
            if not reddit_id:
                continue
                
            entries.append({
                "source_id": f"t3_{reddit_id}", # t3_ is the Reddit prefix for Links/Posts
                "title": entry.title,
                "url": entry.link,
                "author": entry.author if 'author' in entry else "unknown",
                "published_at": entry.published if 'published' in entry else None,
                "content": entry.summary if 'summary' in entry else ""
            })
            
    return entries

async def process_reddit_leads(subreddit: str, monitor_id: str):
    """
    Core business logic for parsing RSS feeds -> Validating them -> Upserting to Database.
    """
    logger.info(f"Starting Reddit Poll Worker for r/{subreddit}")
    
    try:
        raw_entries = await fetch_subreddit_rss(subreddit)
        
        async with AsyncSessionLocal() as session:
            # Get the monitor to check last_processed_id
            monitor = await session.get(ActiveMonitor, monitor_id)
            if not monitor:
                logger.error(f"Cannot process leads. Monitor {monitor_id} not found.")
                return
                
            last_id = monitor.last_processed_id
            new_last_id = last_id
            
            new_leads = 0
            
            for entry in raw_entries:
                # Basic pagination check via ID (Assumes chronological order from RSS)
                if last_id and entry["source_id"] == last_id:
                    break # We've hit items we already processed
                
                # Update our high-water mark if this is the newest item we've seen
                if new_leads == 0:
                    new_last_id = entry["source_id"]
                
                # 1. Graceful Degraded Validation via Pydantic
                # Sanitizes PII and ensures schema meets requirements
                try:
                    lead_data = LeadCreate(
                        title=entry["title"],
                        content=entry["content"],
                        url=entry["url"],
                        source="reddit",
                        source_id=entry["source_id"],
                        author=entry["author"],
                    )
                except Exception as e:
                    logger.warning(f"Failed to validate RSS entry {entry['source_id']}: {e}")
                    continue
                
                # 2. Store to PostgreSQL
                from app.models.database import Lead
                from sqlalchemy import select
                
                # Check if lead already exists
                existing_lead_query = await session.execute(
                    select(Lead).where(Lead.source_id == lead_data.source_id)
                )
                if not existing_lead_query.scalar_one_or_none():
                    logger.debug(f"Saving new lead: {lead_data.title}")
                    db_lead = Lead(
                        id=uuid.uuid4(),
                        title=lead_data.title,
                        description=lead_data.content[:200], # Summary for list view
                        content=lead_data.content,
                        url=lead_data.url,
                        source="reddit",
                        source_id=lead_data.source_id,
                        author=lead_data.author,
                        status="active"
                    )
                    session.add(db_lead)
                    new_leads += 1
            
            if new_leads > 0:
                logger.info(f"r/{subreddit}: Found {new_leads} new leads. Updating cursor to {new_last_id}")
                monitor.last_processed_id = new_last_id
                await session.commit()
            else:
                logger.debug(f"r/{subreddit}: No new leads this polling cycle.")
                
    except Exception as e:
        logger.error(f"Error executing poll worker for r/{subreddit}: {str(e)}")
