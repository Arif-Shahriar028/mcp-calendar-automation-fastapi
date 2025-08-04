from typing import List, Dict, Any, Optional
import json
from datetime import datetime
from config.settings import settings
from src.llm_providers import get_llm_provider, LLMProvider
from src.mcp_client import MCPClient

class ConversationManager:
    def __init__(self):
        self.llm_provider: LLMProvider = get_llm_provider()
        self.mcp_client = MCPClient()
        self.conversation_history: List[Dict[str, str]] = []
        self.system_prompt = self._get_system_prompt()
        
    def _get_system_prompt(self) -> str:
        return """You are an AI assistant that can help users manage their Google Calendar through various tools.

You have access to the following calendar management capabilities:
- List calendars and events
- Create, update, and delete calendar events
- Get details of specific events

When users ask about calendar-related tasks, use the appropriate tools to help them. Always:
1. Understand what the user wants to do
2. Use the right tool(s) to accomplish the task
3. Provide a clear, natural language response about what was done

Be conversational and helpful. If you need more information to complete a task, ask the user for clarification.
"""
    
    async def process_message(self, user_message: str) -> str:
        """Process a user message and return a response"""
        try:
            # Add user message to history
            self.conversation_history.append({
                "role": "user", 
                "content": user_message
            })
            
            # Get available tools from MCP server
            tools = await self.mcp_client.get_available_tools()
            
            # Prepare messages for LLM
            messages = [{"role": "system", "content": self.system_prompt}]
            messages.extend(self.conversation_history)
            
            # Get LLM response
            llm_response = await self.llm_provider.chat_completion(messages, tools)
            
            # Check if LLM wants to use tools
            if llm_response.get("tool_calls"):
                response_content = await self._handle_tool_calls(llm_response["tool_calls"])
                
                # Add tool usage to conversation history
                self.conversation_history.append({
                    "role": "assistant",
                    "content": f"I used tools to help you: {response_content}"
                })
                
                # Get final response from LLM after tool execution
                messages = [{"role": "system", "content": self.system_prompt}]
                messages.extend(self.conversation_history)
                
                final_response = await self.llm_provider.chat_completion(messages)
                assistant_message = final_response["content"] or response_content
            else:
                assistant_message = llm_response["content"] or "I'm sorry, I couldn't process your request."
            
            # Add assistant response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })
            
            # Keep conversation history within limits
            self._trim_conversation_history()
            
            return assistant_message
            
        except Exception as e:
            error_msg = f"I encountered an error: {str(e)}"
            self.conversation_history.append({
                "role": "assistant",
                "content": error_msg
            })
            return error_msg
    
    async def _handle_tool_calls(self, tool_calls: List[Dict[str, Any]]) -> str:
        """Handle tool calls from LLM"""
        results = []
        
        for tool_call in tool_calls:
            tool_name = tool_call["name"]
            
            # Parse arguments
            if isinstance(tool_call["arguments"], str):
                try:
                    arguments = json.loads(tool_call["arguments"])
                except json.JSONDecodeError:
                    arguments = {}
            else:
                arguments = tool_call["arguments"]
            
            try:
                # Execute tool via MCP client
                result = await self.mcp_client.execute_tool(tool_name, arguments)
                
                if result.get("success"):
                    results.append(f"✅ {tool_name}: {result.get('message', 'Success')}")
                    if settings.enable_debug_logs:
                        print(f"Tool {tool_name} executed successfully: {result}")
                else:
                    results.append(f"❌ {tool_name}: {result.get('message', 'Failed')}")
                    
            except Exception as e:
                results.append(f"❌ {tool_name}: Error - {str(e)}")
        
        return "\n".join(results)
    
    def _trim_conversation_history(self):
        """Keep conversation history within configured limits"""
        if len(self.conversation_history) > settings.max_conversation_history:
            # Keep the most recent messages
            self.conversation_history = self.conversation_history[-settings.max_conversation_history:]
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get conversation history"""
        return self.conversation_history.copy()
    
    async def get_server_status(self) -> Dict[str, Any]:
        """Get MCP server status"""
        try:
            is_healthy = await self.mcp_client.health_check()
            server_info = await self.mcp_client.get_server_info() if is_healthy else None
            tools = await self.mcp_client.get_available_tools() if is_healthy else []
            
            return {
                "healthy": is_healthy,
                "server_info": server_info,
                "available_tools": len(tools),
                "tools": [tool["name"] for tool in tools] if tools else []
            }
        except Exception as e:
            return {
                "healthy": False,
                "error": str(e),
                "server_info": None,
                "available_tools": 0,
                "tools": []
            }