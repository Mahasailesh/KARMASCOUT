"""Hacker News API Service - Unlimited FREE Data Source."""

import asyncio
import httpx
from typing import List, Dict, Any, Optional, Union
from datetime import datetime, timezone
import logging

from ..models.schemas import HackerNewsLead
from ..config import settings

logger = logging.getLogger(__name__)


class HackerNewsService:
    """Service for fetching data from Hacker News API (100% FREE)."""
    
    def __init__(self):
        self.base_url = settings.hackernews_base_url
        self.client = None
        self._semaphore = asyncio.Semaphore(settings.max_concurrent_requests)
    
    async def __aenter__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.client:
            await self.client.aclose()
    
    async def _make_request(self, endpoint: str) -> Optional[Union[Dict[str, Any], List]]:
        """Make rate-limited request to Hacker News API."""
        async with self._semaphore:
            try:
                response = await self.client.get(f"{self.base_url}/{endpoint}")
                if response.status_code == 200:
                    return response.json()
                else:
                    logger.warning(f"HN API error: {response.status_code}")
                    return None
            except Exception as e:
                logger.error(f"Error fetching {endpoint}: {e}")
                return None
    
    async def get_new_stories(self, limit: int = 100) -> List[int]:
        """Get IDs of new stories."""
        data = await self._make_request("newstories.json")
        if isinstance(data, list):
            return data[:limit] if data else []
        return []
    
    async def get_top_stories(self, limit: int = 100) -> List[int]:
        """Get IDs of top stories."""
        data = await self._make_request("topstories.json")
        if isinstance(data, list):
            return data[:limit] if data else []
        return []
    
    async def get_story(self, story_id: int) -> Optional[Dict[str, Any]]:
        """Get full story details."""
        data = await self._make_request(f"item/{story_id}.json")
        if isinstance(data, dict):
            return data
        return None
    
    async def get_comments(self, story_id: int, max_depth: int = 3) -> List[Dict[str, Any]]:
        """Get comments for a story (limited depth for performance)."""
        story = await self.get_story(story_id)
        if not story or "kids" not in story:
            return []
        
        comments = []
        comment_queue = [(kid_id, 1) for kid_id in story["kids"][:20]]  # Limit to 20 top comments
        
        while comment_queue:
            comment_id, depth = comment_queue.pop(0)
            if depth > max_depth:
                continue
            
            comment = await self._make_request(f"item/{comment_id}.json")
            if comment:
                comments.append(comment)
                if "kids" in comment and depth < max_depth:
                    comment_queue.extend([(kid_id, depth + 1) for kid_id in comment["kids"][:5]])
        
        return comments
    
    def _extract_business_signals(self, story: Dict[str, Any], comments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract business-relevant signals from story and comments."""
        signals = {
            "has_complaint": False,
            "has_question": False,
            "tech_mentioned": [],
            "competitor_mentioned": False,
            "engagement_level": "low"
        }
        
        text = f"{story.get('title', '')} {story.get('text', '')}".lower()
        comment_text = " ".join([c.get('text', '') for c in comments]).lower()
        combined_text = f"{text} {comment_text}"
        
        # Pain point indicators
        pain_words = ["hate", "problem", "issue", "frustrated", "difficult", "broken", "slow", "expensive"]
        signals["has_complaint"] = any(word in combined_text for word in pain_words)
        
        # Question indicators  
        question_words = ["looking for", "need", "recommend", "suggestion", "alternatives", "options"]
        signals["has_question"] = any(word in combined_text for word in question_words)
        
        # Tech stack mentions
        tech_keywords = ["react", "python", "javascript", "aws", "docker", "kubernetes", "postgresql", "mongodb"]
        signals["tech_mentioned"] = [tech for tech in tech_keywords if tech in combined_text]
        
        # Engagement level
        points = story.get('score', 0)
        comment_count = story.get('descendants', 0)
        if points > 100 or comment_count > 50:
            signals["engagement_level"] = "high"
        elif points > 50 or comment_count > 20:
            signals["engagement_level"] = "medium"
        
        return signals
    
    async def search_leads(
        self, 
        keywords: List[str], 
        exclude_keywords: List[str] = None,
        limit: int = 50
    ) -> List[HackerNewsLead]:
        """Search for business-relevant leads on Hacker News."""
        exclude_keywords = exclude_keywords or []
        leads = []
        
        # Get latest stories
        story_ids = await self.get_new_stories(limit * 2)  # Get more to filter
        
        for story_id in story_ids:
            if len(leads) >= limit:
                break
            
            story = await self.get_story(story_id)
            if not story or story.get('type') != 'story':
                continue
            
            title = story.get('title', '')
            text = story.get('text', '')
            combined_text = f"{title} {text}".lower()
            
            # Filter by keywords
            if keywords and not any(keyword.lower() in combined_text for keyword in keywords):
                continue
            
            # Exclude keywords
            if any(exclude.lower() in combined_text for exclude in exclude_keywords):
                continue
            
            # Get comments for better analysis
            comments = await self.get_comments(story_id)
            
            # Extract business signals
            signals = self._extract_business_signals(story, comments)
            
            # Skip if no strong business signals
            if not (signals["has_complaint"] or signals["has_question"] or signals["tech_mentioned"]):
                continue
            
            # Create lead
            lead = HackerNewsLead(
                hn_id=story_id,
                title=title,
                content=text or story.get('url', ''),
                author=story.get('by', ''),
                url=story.get('url', f"https://news.ycombinator.com/item?id={story_id}"),
                created_at=datetime.fromtimestamp(story.get('time', 0), tz=timezone.utc),
                points=story.get('score', 0),
                comment_count=story.get('descendants', 0),
                submitted_by=story.get('by', ''),
                platform_metadata={
                    "signals": signals,
                    "comments_preview": [c.get('text', '')[:200] for c in comments[:3]]
                }
            )
            
            leads.append(lead)
        
        return leads
    
    async def get_trending_topics(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get trending topics for market intelligence."""
        stories = []
        story_ids = await self.get_top_stories(limit * 2)
        
        for story_id in story_ids[:limit]:
            story = await self.get_story(story_id)
            if story and story.get('type') == 'story':
                stories.append({
                    "id": story_id,
                    "title": story.get('title', ''),
                    "score": story.get('score', 0),
                    "comments": story.get('descendants', 0),
                    "url": story.get('url', ''),
                    "created_at": datetime.fromtimestamp(story.get('time', 0), tz=timezone.utc)
                })
        
        return stories


# Singleton instance for reuse
_hackernews_service = None

def get_hackernews_service() -> HackerNewsService:
    """Get or create HackerNews service instance."""
    global _hackernews_service
    if _hackernews_service is None:
        _hackernews_service = HackerNewsService()
    return _hackernews_service