"""Pydantic settings configuration for KarmaScout - Build-Free-Sell-Paid Strategy."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal, List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    # Database & Cache
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/karmascout"
    REDIS_URL: str = "redis://localhost:6379"
    
    # Supabase (Free Tier)
    supabase_url: str = "https://placeholder.supabase.co"
    supabase_anon_key: str = "placeholder_key"
    supabase_service_role_key: str | None = None
    
    # AI Providers - 100% FREE Options
    # Ollama (FREE, local) - Default
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"  # or mistral, gemma2, phi3, etc.
    
    # Groq (free tier, cloud) - Backup option
    groq_api_key: str | None = None
    
    # Provider selection: "ollama" (default, free) or "groq" (free tier)
    ai_provider: Literal["ollama", "groq"] = "ollama"
    
    # Reddit API (Free Tier - 100 requests/minute)
    reddit_client_id: str | None = None
    reddit_client_secret: str | None = None
    reddit_redirect_uri: str = "http://localhost:8000/api/auth/callback/reddit"
    reddit_user_agent: str = "KarmaScout/1.0 (Open Source Reddit Intelligence Platform)"
    reddit_rate_limit: int = 100  # requests per minute for free tier
    
    # Multi-Platform Configuration
    enabled_platforms: List[str] = ["reddit", "hackernews", "lobste.rs"]
    
    # Hacker News API (Unlimited FREE)
    hackernews_base_url: str = "https://hacker-news.firebaseio.com/v0"
    
    # Lobste.rs API (Developer Tier - FREE)
    lobste_rs_base_url: str = "https://lobste.rs"
    
    # Freemium Configuration
    free_tier_limits: dict = {
        "monitored_subreddits": 5,
        "ai_drafts_per_month": 10,
        "team_members": 1,
        "historical_data_days": 7,
        "platforms": ["reddit", "hackernews"]
    }
    
    # App Config
    poll_interval_minutes: int = 5
    max_concurrent_requests: int = 3  # Rate limiting for free APIs
    
    # Business Configuration
    app_name: str = "KarmaScout"
    app_version: str = "1.0.0"
    app_description: str = "Multi-Platform Reddit Intelligence for Indie Hackers & Agencies"


settings = Settings()
