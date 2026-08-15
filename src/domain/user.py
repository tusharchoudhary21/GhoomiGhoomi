from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class User(BaseModel):
    """Domain model representing an authenticated user."""
    uid: str = Field(..., description="Unique Firebase User ID")
    email: str = Field(..., description="User's registered email address")
    display_name: Optional[str] = Field(None, description="User's display name")
    photo_url: Optional[str] = Field(None, description="URL of user's profile photo")
    provider: str = Field("email", description="Authentication provider (e.g. email, google.com, mock)")
    created_at: Optional[str] = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="ISO timestamp of account creation")
