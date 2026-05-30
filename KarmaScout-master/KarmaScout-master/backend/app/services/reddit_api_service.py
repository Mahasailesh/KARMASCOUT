"""Reddit API Service - Official Free Tier Integration."""

import asyncio
import httpx
import praw
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
import logging

from ..models import RedditLead
from ..config import settings

logger = logging.getLogger(__name__)


class RedditService:
    """Service for fetching data from Reddit API (Free Tier - 100 requests/minute)."""
    
    def __init__(self, user_credentials: Optional[Dict[str, str]] = None):
        """
        Initialize Reddit service.
        
        Args:
            user_credentials: Optional user-provided OAuth credentials
        """
        self.user_credentials = user_credentials
        self.reddit_instance = None
        self._rate_limiter = asyncio.Semaphore(settings.reddit_rate_limit // 60)  # 100 req/min
        self._request_times = []
    
    async def _create_reddit_instance(self):
        """Create Reddit API instance with credentials."""
        if self.user_credentials:
            # User-provided credentials (federated model)
            self.reddit_instance = praw.Reddit(
                client_id=self.user_credentials.get("client_id", settings.reddit_client_id),
                client_secret=self.user_credentials.get("client_secret", settings.reddit_client_secret),
                user_agent=settings.reddit_user_agent,
                read_only=True
            )
        else:
            # App credentials
            self.reddit_instance = praw.Reddit(
                client_id=settings.reddit_client_id,
                client_secret=settings.reddit_client_secret,
                user_agent=settings.reddit_user_agent,
                read_only=True
            )
    
    async def _check_rate_limit(self):
        """Check and enforce rate limiting."""
        now = asyncio.get_event_loop().time()
        
        # Remove requests older than 1 minute
        self._request_times = [t for t in self._request_times if now - t < 60]
        
        # Wait if we've exceeded the limit
        if len(self._request_times) >= settings.reddit_rate_limit:
            sleep_time = 60 - (now - self._request_times[0])
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
        
        self._request_times.append(now)
    
    async def get_subreddit_posts(self, subreddit: str, limit: int = 50) -> List[RedditLead]:
        """Get posts from a specific subreddit."""
        await self._check_rate_limit()
        
        if not self.reddit_instance:
            await self._create_reddit_instance()
        
        try:
            subreddit_obj = self.reddit_instance.subreddit(subreddit)
            posts = []
            
            for submission in subreddit_obj.new(limit=limit):
                lead = RedditLead(
                    reddit_id=submission.id,
                    external_id=submission.id,
                    title=submission.title,
                    content=self._get_post_content(submission),
                    author=str(submission.author) if submission.author else "[deleted]",
                    url=f"https://www.reddit.com{submission.permalink}",
                    created_at=datetime.fromtimestamp(submission.created_utc, tz=timezone.utc),
                    subreddit=subreddit,
                    upvotes=submission.score,
                    comments=submission.num_comments,
                    author_karma=getattr(submission.author, 'comment_karma', 0) if submission.author else 0,
                    platform_metadata={
                        "is_self_post": submission.is_self,
                        "flair": getattr(submission, 'link_flair_text', None),
                        "gildings": submission.gildings,
                        "over_18": submission.over_18,
                        "stickied": submission.stickied
                    }
                )
                posts.append(lead)
            
            return posts
            
        except Exception as e:
            logger.error(f"Error fetching posts from r/{subreddit}: {e}")
            return []
    
    def _get_post_content(self, submission) -> str:
        """Extract content from Reddit submission."""
        if submission.is_self:
            return submission.selftext or ""
        else:
            return submission.url or ""
    
    def _extract_business_signals(self, submission) -> Dict[str, Any]:
        """Extract business-relevant signals from Reddit post."""
        title = submission.title.lower()
        content = self._get_post_content(submission).lower()
        combined_text = f"{title} {content}"
        
        signals = {
            "has_complaint": False,
            "has_question": False,
            "competitor_mentioned": False,
            "pain_indicators": [],
            "engagement_potential": "low"
        }
        
        # Pain point indicators
        pain_words = ["hate", "problem", "issue", "frustrated", "difficult", "broken", "slow", "expensive", "alternative", "replace", "switch"]
        signals["pain_indicators"] = [word for word in pain_words if word in combined_text]
        signals["has_complaint"] = len(signals["pain_indicators"]) > 0
        
        # Question indicators
        question_patterns = ["looking for", "need", "recommend", "suggestion", "alternatives", "options", "best", "vs", "versus"]
        signals["has_question"] = any(pattern in combined_text for pattern in question_patterns)
        
        # High engagement indicators
        if submission.score > 100 or submission.num_comments > 50:
            signals["engagement_potential"] = "high"
        elif submission.score > 50 or submission.num_comments > 20:
            signals["engagement_potential"] = "medium"
        
        return signals
    
    async def search_leads(
        self, 
        keywords: List[str], 
        exclude_keywords: List[str] = None,
        subreddits: List[str] = None,
        limit_per_subreddit: int = 25
    ) -> List[RedditLead]:
        """Search for business-relevant leads on Reddit."""
        exclude_keywords = exclude_keywords or []
        subreddits = subreddits or ["startups", "SaaS", "Entrepreneur", "smallbusiness"]
        
        leads = []
        
        for subreddit in subreddits:
            if len(leads) >= limit_per_subreddit * len(subreddits):
                break
            
            posts = await self.get_subreddit_posts(subreddit, limit_per_subreddit * 2)
            
            for post in posts:
                # Check inclusion keywords
                if keywords and not any(keyword.lower() in f"{post.title} {post.content}".lower() for keyword in keywords):
                    continue
                
                # Check exclusion keywords
                if any(exclude.lower() in f"{post.title} {post.content}".lower() for exclude in exclude_keywords):
                    continue
                
                # Extract business signals
                # Note: We can't access submission object here, so we'll extract from lead data
                signals = self._extract_signals_from_lead(post)
                post.platform_metadata["signals"] = signals
                
                # Only include posts with strong business signals
                if signals["has_complaint"] or signals["has_question"]:
                    leads.append(post)
        
        return leads
    
    def _extract_signals_from_lead(self, lead: RedditLead) -> Dict[str, Any]:
        """Extract business signals from lead data."""
        title = lead.title.lower()
        content = lead.content.lower()
        combined_text = f"{title} {content}"
        
        signals = {
            "has_complaint": False,
            "has_question": False,
            "pain_indicators": [],
            "engagement_potential": "low"
        }
        
        # Pain point indicators
        pain_words = ["hate", "problem", "issue", "frustrated", "difficult", "broken", "slow", "expensive", "alternative"]
        signals["pain_indicators"] = [word for word in pain_words if word in combined_text]
        signals["has_complaint"] = len(signals["pain_indicators"]) > 0
        
        # Question indicators
        question_patterns = ["looking for", "need", "recommend", "suggestion", "alternatives"]
        signals["has_question"] = any(pattern in combined_text for pattern in question_patterns)
        
        # High engagement indicators
        if lead.upvotes > 100 or lead.comments > 50:
            signals["engagement_potential"] = "high"
        elif lead.upvotes > 50 or lead.comments > 20:
            signals["engagement_potential"] = "medium"
        
        return signals
    
    async def get_user_subreddits(self) -> List[str]:
        """Get user's subscribed subreddits for personalized monitoring."""
        await self._check_rate_limit()
        
        if not self.reddit_instance:
            await self._create_reddit_instance()
        
        try:
            # Note: This requires user authentication
            if not self.reddit_instance.user.me():
                return []
            
            subreddits = []
            for subreddit in self.reddit_instance.user.subreddits(limit=None):
                subreddits.append(subreddit.display_name)
                if len(subreddits) >= 100:  # Limit to prevent excessive API calls
                    break
            
            return subreddits
            
        except Exception as e:
            logger.error(f"Error fetching user subreddits: {e}")
            return []
    
    async def get_post_details(self, reddit_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific Reddit post."""
        await self._check_rate_limit()
        
        if not self.reddit_instance:
            await self._create_reddit_instance()
        
        try:
            submission = self.reddit_instance.submission(reddit_id)
            
            return {
                "id": submission.id,
                "title": submission.title,
                "content": self._get_post_content(submission),
                "author": str(submission.author) if submission.author else "[deleted]",
                "url": f"https://www.reddit.com{submission.permalink}",
                "created_at": datetime.fromtimestamp(submission.created_utc, tz=timezone.utc),
                "subreddit": submission.subreddit.display_name,
                "upvotes": submission.score,
                "comments": submission.num_comments,
                "author_karma": getattr(submission.author, 'comment_karma', 0) if submission.author else 0
            }
            
        except Exception as e:
            logger.error(f"Error fetching post details for {reddit_id}: {e}")
            return None


# Singleton instance for app credentials
_reddit_service = None

def get_reddit_service(user_credentials: Optional[Dict[str, str]] = None) -> RedditService:
    """Get or create Reddit service instance."""
    if user_credentials:
        return RedditService(user_credentials)
    
    global _reddit_service
    if _reddit_service is None:
        _reddit_service = RedditService()
    return _reddit_service