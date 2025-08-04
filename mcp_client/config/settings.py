from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # LLM Configuration
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    llm_provider: str = "openai"  # openai or anthropic
    llm_model: str = "gpt-4-turbo-preview"
    
    # MCP Server Configuration
    mcp_server_url: str = "http://localhost:8000"
    mcp_server_timeout: int = 30
    
    # Client Configuration
    max_conversation_history: int = 50
    enable_debug_logs: bool = False
    
    class Config:
        env_file = ".env"

settings = Settings()