"""Pydantic models for KarmaScout Multi-Platform Intelligence."""

from pydantic import BaseModel, Field, HttpUrl
from typing import Literal, Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID


class RedditLead(BaseModel):
    """Reddit-specific lead data."""
    platform: Literal["reddit"] = "reddit"
    reddit_id: str
    external_id: str  # Will store reddit_id
    title: str
    content: str
    author: str
    url: HttpUrl
    created_at: datetime
    subreddit: str
    upvotes: Optional[int] = 0
    comments: Optional[int] = 0
    author_karma: Optional[int] = 0
    awards: Optional[List[str]] = []
    
    # Platform-specific metadata
    platform_metadata: Dict[str, Any] = {}


class HackerNewsLead(BaseModel):
    """Hacker News specific lead data."""
    platform: Literal["hackernews"] = "hackernews"
    hn_id: int
    external_id: str  # Will store str(hn_id)
    title: str
    content: str
    author: str
    url: HttpUrl
    created_at: datetime
    points: Optional[int] = 0
    comment_count: Optional[int] = 0
    submitted_by: str
    
    # Platform-specific metadata
    platform_metadata: Dict[str, Any] = {}


class LobstersLead(BaseModel):
    """Lobste.rs specific lead data."""
    platform: Literal["lobste.rs"] = "lobste.rs"
    lobsters_id: str
    external_id: str  # Will store lobsters_id
    title: str
    content: str
    author: str
    url: HttpUrl
    created_at: datetime
    score: Optional[int] = 0
    comment_count: Optional[int] = 0
    tags: Optional[List[str]] = []
    
    # Platform-specific metadata
    platform_metadata: Dict[str, Any] = {}


class PlatformLead(BaseModel):
    """Union type for cross-platform leads."""
    root: Dict[Literal["reddit", "hackernews", "lobste.rs"], RedditLead | HackerNewsLead | LobstersLead]


class LeadCreate(BaseModel):
    """Schema for creating a new lead."""
    platform: Literal["reddit", "hackernews", "lobste.rs"]
    external_id: str
    title: str
    content: str
    author: str
    url: HttpUrl
    created_at: datetime
    opportunity_score: float = Field(ge=0, le=10)
    draft_reply: Optional["DraftReply"] = None
    user_id: UUID
    platform_metadata: Dict[str, Any] = {}


class Lead(BaseModel):
    """Schema for lead response from database."""
    id: UUID
    user_id: UUID
    platform: Literal["reddit", "hackernews", "lobste.rs"]
    external_id: str
    title: str
    content: str
    author: str
    url: HttpUrl
    created_at: datetime
    opportunity_score: float
    draft_reply: Optional["DraftReply"] = None
    status: Literal["new", "dismissed", "actioned"] = "new"
    platform_metadata: Dict[str, Any] = {}
    updated_at: datetime
    
    class Config:
        from_attributes = True


class LeadUpdate(BaseModel):
    """Schema for updating lead status."""
    status: Literal["new", "dismissed", "actioned"]


class DraftReply(BaseModel):
    """Schema for AI-generated draft replies."""
    casual: str
    helpful: str
    empathetic: str
    platform_specific_tips: Optional[str] = None


class UserSettings(BaseModel):
    """Enhanced user settings for multi-platform monitoring."""
    user_id: UUID
    
    # Monitoring Configuration
    keywords: List[str] = []
    exclude_keywords: List[str] = []
    competitors: List[str] = []
    
    # Platform Preferences
    enabled_platforms: List[Literal["reddit", "hackernews", "lobste.rs"]] = ["reddit", "hackernews"]
    
    # Reddit-specific
    monitored_subreddits: List[str] = []
    
    # HackerNews-specific
    hn_keywords_boost: List[str] = []  # Keywords that get higher weight on HN
    
    # Lobste.rs-specific
    lobsters_tags: List[str] = []
    
    # AI Preferences
    ai_model_preference: str = "llama3.2"
    draft_style: Literal["casual", "helpful", "empathetic", "mixed"] = "mixed"


class UserSubscription(BaseModel):
    """User subscription and usage tracking."""
    user_id: UUID
    tier: Literal["free", "starter", "pro", "enterprise"] = "free"
    
    # Usage Limits
    monitored_subreddits_used: int = 0
    ai_drafts_used_month: int = 0
    team_members_used: int = 1
    
    # Usage History
    last_billing_date: Optional[datetime] = None
    monthly_usage_reset: Optional[datetime] = None


class TeamWorkspace(BaseModel):
    """Team collaboration features."""
    workspace_id: UUID
    owner_id: UUID
    name: str
    members: List[UUID] = []
    shared_leads: List[UUID] = []
    approval_workflows: Dict[str, Any] = {}
    created_at: datetime


class AnalyticsEvent(BaseModel):
    """Analytics and performance tracking."""
    event_id: UUID
    user_id: UUID
    event_type: Literal["lead_generated", "lead_actioned", "draft_used", "platform_accessed"]
    platform: Optional[str] = None
    metadata: Dict[str, Any] = {}
    timestamp: datetime


class APIUsage(BaseModel):
    """API usage tracking for rate limiting."""
    user_id: UUID
    platform: str
    requests_this_minute: int = 0
    requests_today: int = 0
    last_request_time: datetime
    reset_time: datetime
