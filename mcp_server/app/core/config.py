from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    app_name: str = "Google Calendar MCP Server"
    debug: bool = False
    host: str = "127.0.0.1"
    port: int = 8000
    
    # Google Calendar API settings
    google_client_id: Optional[str] = None
    google_client_secret: Optional[str] = None
    google_redirect_uri: str = "http://localhost:8000/auth/callback"
    google_scopes: list = [
        "https://www.googleapis.com/auth/calendar",
        "https://www.googleapis.com/auth/calendar.events"
    ]
    
    # MCP settings
    mcp_server_name: str = "google-calendar-mcp"
    mcp_version: str = "1.0.0"
    
    class Config:
        env_file = ".env"

settings = Settings()