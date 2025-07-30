from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, calendar, mcp
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    description="A FastAPI-based MCP server for Google Calendar automation",
    version=settings.mcp_version,
    debug=settings.debug
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(calendar.router)
app.include_router(mcp.router)

@app.get("/")
async def root():
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.mcp_version,
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": settings.mcp_server_name}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )