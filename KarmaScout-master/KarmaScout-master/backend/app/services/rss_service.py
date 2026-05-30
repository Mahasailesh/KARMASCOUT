"""RSS Feed service for polling Reddit."""

import asyncio
import random
import httpx
import feedparser
from typing import TypedDict


class RedditPost(TypedDict):
    """Typed dict for parsed Reddit RSS post."""
    reddit_id: str
    title: str
    content: str
    subreddit: str
    author: str
    url: str


# User-Agent per SECURITY_GUIDELINES.md
USER_AGENT = "KarmaScout/1.0 (+https://github.com/karmascout)"


async def fetch_subreddit_feed(subreddit: str) -> list[RedditPost]:
    """
    Fetch and parse RSS feed from a subreddit.
    
    Args:
        subreddit: Name of the subreddit (without r/)
    
    Returns:
        List of parsed Reddit posts
    """
    url = f"https://www.reddit.com/r/{subreddit}/new/.rss"
    
    async with httpx.AsyncClient() as client:
        # Add jitter delay per SECURITY_GUIDELINES.md (rate limit compliance)
        jitter = random.uniform(0.5, 1.5)
        await asyncio.sleep(jitter)
        
        response = await client.get(
            url,
            headers={"User-Agent": USER_AGENT},
            follow_redirects=True,
        )
        response.raise_for_status()
    
    # Parse RSS feed
    feed = feedparser.parse(response.text)
    
    posts: list[RedditPost] = []
    for entry in feed.entries:
        # Extract Reddit post ID from the entry ID
        # Format: t3_xxxxx
        reddit_id = entry.id.split("_")[-1] if hasattr(entry, "id") else ""
        
        posts.append({
            "reddit_id": reddit_id,
            "title": entry.title,
            "content": entry.get("summary", ""),
            "subreddit": subreddit,
            "author": entry.get("author", ""),
            "url": entry.link,
        })
    
    return posts


def filter_posts_by_keywords(
    posts: list[RedditPost],
    include_keywords: list[str],
    exclude_keywords: list[str],
) -> list[RedditPost]:
    """
    Filter posts by inclusion and exclusion keywords.
    
    Args:
        posts: List of Reddit posts to filter
        include_keywords: Keywords that must be present
        exclude_keywords: Keywords that must NOT be present
    
    Returns:
        Filtered list of posts
    """
    filtered: list[RedditPost] = []
    
    for post in posts:
        text = f"{post['title']} {post['content']}".lower()
        
        # Check exclusion keywords first
        if any(kw.lower() in text for kw in exclude_keywords):
            continue
        
        # Check inclusion keywords (at least one must match)
        if include_keywords:
            if not any(kw.lower() in text for kw in include_keywords):
                continue
        
        filtered.append(post)
    
    return filtered
