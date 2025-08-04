import httpx
import json
from typing import Dict, Any, List, Optional
from config.settings import settings

class MCPClient:
    def __init__(self):
        self.base_url = settings.mcp_server_url
        self.timeout = settings.mcp_server_timeout
        self._tools_cache: Optional[List[Dict[str, Any]]] = None
    
    async def get_server_info(self) -> Dict[str, Any]:
        """Get MCP server information"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.base_url}/mcp/info")
            response.raise_for_status()
            return response.json()
    
    async def get_available_tools(self, force_refresh: bool = False) -> List[Dict[str, Any]]:
        """Get available tools from MCP server"""
        if self._tools_cache is None or force_refresh:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/mcp/tools")
                response.raise_for_status()
                data = response.json()
                self._tools_cache = data.get("tools", [])
        
        return self._tools_cache
    
    async def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool on the MCP server"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/mcp/execute/{tool_name}",
                json=arguments,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return response.json()
    
    async def health_check(self) -> bool:
        """Check if MCP server is healthy"""
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(f"{self.base_url}/health")
                response.raise_for_status()
                data = response.json()
                return data.get("status") == "healthy"
        except Exception:
            return False
    
    def format_tools_for_llm(self, tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format tools for LLM consumption"""
        return tools  # Tools are already in the correct format from our server