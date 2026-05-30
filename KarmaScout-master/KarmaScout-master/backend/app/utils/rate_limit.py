import time
import redis.asyncio as redis
from fastapi import HTTPException
from app.config import settings

# Initialize Redis client globally
redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

class RateLimitException(Exception):
    pass

async def check_reddit_rate_limit(buffer: int = 5):
    """
    Implements a robust sliding window rate limiter using Redis.
    Ensures that parallel background workers collectively do not exceed the 100 requests/minute limit.
    Raises an HTTPException (or custom exception for background tasks) if limit is approached.
    """
    key = "reddit_api_sliding_window"
    max_requests = settings.reddit_rate_limit - buffer
    window_size = 60  # seconds

    current_time = time.time()
    
    # Use a Redis transaction (pipeline) to ensure atomicity
    async with redis_client.pipeline(transaction=True) as pipe:
        # 1. Remove timestamps older than our 60-second window
        pipe.zremrangebyscore(key, 0, current_time - window_size)
        
        # 2. Count the number of requests currently in the window
        pipe.zcard(key)
        
        # 3. Add the current request's timestamp
        pipe.zadd(key, {str(current_time): current_time})
        
        # 4. Set an expiration on the whole sorted set so it cleans up if idle
        pipe.expire(key, window_size * 2)
        
        results = await pipe.execute()
        
    current_requests = results[1]
    
    if current_requests >= max_requests:
        # If we exceeded, log it and prevent the request
        raise RateLimitException(f"Reddit rate limit threshold reached. {current_requests}/{max_requests} used in the last 60 seconds.")
        
    return True
