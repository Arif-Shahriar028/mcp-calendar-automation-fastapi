from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from app.services.mcp_server import MCPCalendarServer

router = APIRouter(prefix="/mcp", tags=["MCP Server"])
mcp_server = MCPCalendarServer()

@router.get("/info")
async def get_server_info():
    return mcp_server.get_server_info()

@router.get("/tools")
async def get_available_tools():
    return {
        "tools": mcp_server.get_available_tools(),
        "count": len(mcp_server.get_available_tools())
    }

@router.post("/execute/{tool_name}")
async def execute_tool(tool_name: str, arguments: Dict[str, Any] = None):
    if arguments is None:
        arguments = {}
    
    if tool_name not in mcp_server.tools:
        raise HTTPException(
            status_code=404, 
            detail=f"Tool '{tool_name}' not found. Available tools: {list(mcp_server.tools.keys())}"
        )
    
    try:
        result = await mcp_server.execute_tool(tool_name, arguments)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error executing tool '{tool_name}': {str(e)}"
        )