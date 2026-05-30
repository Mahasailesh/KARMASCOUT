from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
import httpx
import uuid
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.models.database import UserRedditOAuth, User

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

REDDIT_AUTH_URL = "https://www.reddit.com/api/v1/authorize"
REDDIT_TOKEN_URL = "https://www.reddit.com/api/v1/access_token"

@router.get("/login/reddit")
async def reddit_login():
    """Redirects the user to the Reddit Auth page ensuring 'read' scope."""
    if not settings.reddit_client_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Reddit Client ID not configured. Please add REDDIT_CLIENT_ID to your backend/.env file."
        )
    
    # In a real app, generate a secure random state and store it in session
    state = "RANDOM_STATE"
    url = (
        f"{REDDIT_AUTH_URL}?"
        f"client_id={settings.reddit_client_id}&"
        f"response_type=code&"
        f"state={state}&"
        f"redirect_uri={settings.reddit_redirect_uri}&"
        f"duration=permanent&"
        f"scope=read identity"
    )
    return RedirectResponse(url)

@router.get("/callback/reddit")
async def reddit_callback(code: str, state: str, error: str = None, session: AsyncSession = Depends(get_db)):
    """Handles the OAuth callback, exchanges code for tokens, and stores them."""
    if error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"OAuth error: {error}")
        
    if not settings.reddit_client_id or not settings.reddit_client_secret:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Reddit API credentials not configured"
        )
        
    async with httpx.AsyncClient() as client:
        auth = httpx.BasicAuth(settings.reddit_client_id, settings.reddit_client_secret)
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": settings.reddit_redirect_uri
        }
        headers = {"User-Agent": settings.reddit_user_agent}
        
        response = await client.post(REDDIT_TOKEN_URL, auth=auth, data=data, headers=headers)
        
        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Failed to retrieve Reddit access token: {response.text}"
            )
            
        tokens = response.json()
        
        access_token = tokens.get("access_token")
        refresh_token = tokens.get("refresh_token")
        scope = tokens.get("scope")
        expires_in = tokens.get("expires_in")
        
        expires_at = datetime.utcnow() + timedelta(seconds=expires_in) if expires_in else None
        
        # TODO: Find real authenticated user ID via JWT instead of this temporary scaffolding.
        # DUMMY user creation/lookup for testing purposes without full auth guard
        dummy_email = "test.reddit@karmascout.local"
        from sqlalchemy import select
        
        query = await session.execute(select(User).where(User.email == dummy_email))
        user_record = query.scalar_one_or_none()
        
        if not user_record:
            new_user = User(
                id=uuid.uuid4(),
                email=dummy_email,
                username="reddit_tester",
                hashed_password="dummy_hash_for_testing"
            )
            session.add(new_user)
            await session.flush()
            user_id = new_user.id
        else:
            user_id = user_record.id
            
        # Store or update OAuth tokens
        oauth_record = await session.get(UserRedditOAuth, user_id)
        if not oauth_record:
            oauth_record = UserRedditOAuth(
                user_id=user_id,
                access_token=access_token,
                refresh_token=refresh_token or "",
                expires_at=expires_at,
                scope=scope
            )
            session.add(oauth_record)
        else:
            oauth_record.access_token = access_token
            if refresh_token:
                oauth_record.refresh_token = refresh_token
            if expires_at:
                oauth_record.expires_at = expires_at
            if scope:
                oauth_record.scope = scope
            
        await session.commit()
        
        return {"status": "success", "message": "Reddit linked successfully.", "user_id": str(user_id)}
