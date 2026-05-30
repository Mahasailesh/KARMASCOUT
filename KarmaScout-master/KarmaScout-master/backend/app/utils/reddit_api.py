import httpx
import logging
from typing import Dict, Any, Optional
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type

from app.config import settings
from app.utils.rate_limit import check_reddit_rate_limit, RateLimitException

logger = logging.getLogger(__name__)

class RedditAPIError(Exception):
    """Custom exception for Reddit API non-200 responses."""
    pass

@retry(
    wait=wait_exponential(multiplier=1, min=4, max=60), 
    stop=stop_after_attempt(5),
    retry=retry_if_exception_type((RateLimitException, httpx.RequestError, httpx.HTTPStatusError))
)
async def fetch_reddit_json(endpoint: str, access_token: Optional[str] = None) -> Dict[str, Any]:
    """
    Fetches JSON data from the Reddit API.
    Uses the Redis sliding-window rate limit check before executing.
    Retries up to 5 times with exponential backoff if the rate limit is hit or network fails.
    
    Args:
        endpoint: The Reddit API path to hit (e.g., '/r/programming/new.json')
        access_token: If provided, hits oauth.reddit.com. Otherwise hits www.reddit.com public endpoint.
    """
    # 1. Enforce global rate limiter
    await check_reddit_rate_limit(buffer=5)
    
    # 2. Build request properties
    headers = {"User-Agent": settings.reddit_user_agent}
    if access_token:
        base_url = "https://oauth.reddit.com"
        headers["Authorization"] = f"Bearer {access_token}"
    else:
        base_url = "https://www.reddit.com"
        
    url = f"{base_url}{endpoint}"
    
    # 3. Execute request
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            logger.debug(f"Fetching Reddit API: {url}")
            response = await client.get(url, headers=headers)
            
            # Immediately trigger a retry if Reddit explicitly tells us we hit the limit
            if response.status_code == 429:
                raise RateLimitException("Reddit returned HTTP 429 Too Many Requests")
                
            response.raise_for_status()
            return response.json()
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred while fetching Reddit: {e.response.status_code} - {e.response.text}")
            # If it's a 4xx error (other than 429), don't retry, just raise
            if 400 <= e.response.status_code < 500 and e.response.status_code != 429:
                raise RedditAPIError(f"Reddit API Error {e.response.status_code}: {e.response.text}") from e
            raise  # Let Tenacity handle the retry for 5xx errors
            
        except httpx.RequestError as e:
            logger.error(f"Network error while connecting to Reddit: {str(e)}")
            raise
