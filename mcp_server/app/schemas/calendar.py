from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class EventCreate(BaseModel):
    summary: str
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime
    timezone: str = "UTC"
    attendees: Optional[List[str]] = None

class EventUpdate(BaseModel):
    summary: Optional[str] = None
    description: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    timezone: Optional[str] = None
    attendees: Optional[List[str]] = None

class EventResponse(BaseModel):
    id: str
    summary: str
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime
    creator: Optional[str] = None
    attendees: Optional[List[str]] = None
    html_link: str

class CalendarResponse(BaseModel):
    id: str
    summary: str
    description: Optional[str] = None
    primary: Optional[bool] = False

class AuthResponse(BaseModel):
    authorization_url: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    expires_in: Optional[int] = None