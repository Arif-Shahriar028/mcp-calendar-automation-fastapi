from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import json
import httpx
import openai
import anthropic
from config.settings import settings

class LLMProvider(ABC):
    @abstractmethod
    async def chat_completion(self, messages: List[Dict[str, str]], tools: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        pass

class OpenAIProvider(LLMProvider):
    def __init__(self):
        self.client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
    
    async def chat_completion(self, messages: List[Dict[str, str]], tools: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        kwargs = {
            "model": settings.llm_model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        if tools:
            kwargs["tools"] = self._format_tools_for_openai(tools)
            kwargs["tool_choice"] = "auto"
        
        response = await self.client.chat.completions.create(**kwargs)
        
        return {
            "content": response.choices[0].message.content,
            "tool_calls": self._extract_tool_calls(response.choices[0].message) if hasattr(response.choices[0].message, 'tool_calls') else None,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                "completion_tokens": response.usage.completion_tokens if response.usage else 0,
                "total_tokens": response.usage.total_tokens if response.usage else 0
            }
        }
    
    def _format_tools_for_openai(self, tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        formatted_tools = []
        for tool in tools:
            formatted_tools.append({
                "type": "function",
                "function": {
                    "name": tool["name"],
                    "description": tool["description"],
                    "parameters": tool["input_schema"]
                }
            })
        return formatted_tools
    
    def _extract_tool_calls(self, message) -> Optional[List[Dict[str, Any]]]:
        if not hasattr(message, 'tool_calls') or not message.tool_calls:
            return None
        
        tool_calls = []
        for tool_call in message.tool_calls:
            tool_calls.append({
                "id": tool_call.id,
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments
            })
        return tool_calls

class AnthropicProvider(LLMProvider):
    def __init__(self):
        self.client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
    
    async def chat_completion(self, messages: List[Dict[str, str]], tools: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        # Convert messages format for Anthropic
        system_message = None
        conversation_messages = []
        
        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                conversation_messages.append(msg)
        
        kwargs = {
            "model": settings.llm_model,
            "messages": conversation_messages,
            "max_tokens": 2000,
            "temperature": 0.7
        }
        
        if system_message:
            kwargs["system"] = system_message
        
        if tools:
            kwargs["tools"] = self._format_tools_for_anthropic(tools)
        
        response = await self.client.messages.create(**kwargs)
        
        # Extract tool calls from response
        tool_calls = None
        content = ""
        
        for content_block in response.content:
            if content_block.type == "text":
                content += content_block.text
            elif content_block.type == "tool_use":
                if tool_calls is None:
                    tool_calls = []
                tool_calls.append({
                    "id": content_block.id,
                    "name": content_block.name,
                    "arguments": content_block.input
                })
        
        return {
            "content": content,
            "tool_calls": tool_calls,
            "usage": {
                "prompt_tokens": response.usage.input_tokens if hasattr(response, 'usage') else 0,
                "completion_tokens": response.usage.output_tokens if hasattr(response, 'usage') else 0,
                "total_tokens": (response.usage.input_tokens + response.usage.output_tokens) if hasattr(response, 'usage') else 0
            }
        }
    
    def _format_tools_for_anthropic(self, tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        formatted_tools = []
        for tool in tools:
            formatted_tools.append({
                "name": tool["name"],
                "description": tool["description"],
                "input_schema": tool["input_schema"]
            })
        return formatted_tools

class LocalLLMProvider(LLMProvider):
    def __init__(self):
        self.base_url = settings.local_llm_url
        self.model = settings.local_llm_model
    
    async def chat_completion(self, messages: List[Dict[str, str]], tools: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        # Format messages for local LLM
        formatted_messages = []
        for msg in messages:
            formatted_messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        # If tools are provided, add them to the system message
        if tools:
            system_content = self._create_system_prompt_with_tools(tools)
            # Find system message and update it, or create one
            system_found = False
            for msg in formatted_messages:
                if msg["role"] == "system":
                    msg["content"] += "\n\n" + system_content
                    system_found = True
                    break
            
            if not system_found:
                formatted_messages.insert(0, {
                    "role": "system",
                    "content": system_content
                })
        
        payload = {
            "model": self.model,
            "messages": formatted_messages,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "max_tokens": 2000
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(self.base_url, json=payload)
                response.raise_for_status()
                data = response.json()
                
                # Extract response content
                content = data.get("message", {}).get("content", "")
                
                # Try to extract tool calls from content if tools were provided
                tool_calls = None
                if tools:
                    tool_calls = self._extract_tool_calls_from_content(content)
                
                return {
                    "content": content,
                    "tool_calls": tool_calls,
                    "usage": {
                        "prompt_tokens": 0,  # Local models don't always provide this
                        "completion_tokens": 0,
                        "total_tokens": 0
                    }
                }
        except Exception as e:
            return {
                "content": f"Error calling local LLM: {str(e)}",
                "tool_calls": None,
                "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            }
    
    def _create_system_prompt_with_tools(self, tools: List[Dict[str, Any]]) -> str:
        tools_description = "You have access to the following tools:\n\n"
        
        for tool in tools:
            tools_description += f"**{tool['name']}**: {tool['description']}\n"
            if 'input_schema' in tool and 'properties' in tool['input_schema']:
                tools_description += "Parameters:\n"
                for param, details in tool['input_schema']['properties'].items():
                    required = " (required)" if param in tool['input_schema'].get('required', []) else ""
                    tools_description += f"- {param}: {details.get('description', 'No description')}{required}\n"
            tools_description += "\n"
        
        tools_description += """
When you want to use a tool, respond with a JSON object in this exact format:
{
    "tool_call": {
        "name": "tool_name",
        "arguments": {
            "parameter": "value"
        }
    },
    "reasoning": "Why you're using this tool"
}

If you don't need to use any tools, just respond normally."""
        
        return tools_description
    
    def _extract_tool_calls_from_content(self, content: str) -> Optional[List[Dict[str, Any]]]:
        """Extract tool calls from LLM response content"""
        try:
            # Look for JSON objects in the response
            import re
            json_pattern = r'\{[^{}]*"tool_call"[^{}]*\{[^}]*\}[^}]*\}'
            matches = re.findall(json_pattern, content, re.DOTALL)
            
            tool_calls = []
            for match in matches:
                try:
                    parsed = json.loads(match)
                    if "tool_call" in parsed:
                        tool_call = parsed["tool_call"]
                        tool_calls.append({
                            "id": f"call_{len(tool_calls)}",
                            "name": tool_call["name"],
                            "arguments": tool_call["arguments"]
                        })
                except json.JSONDecodeError:
                    continue
            
            return tool_calls if tool_calls else None
        except Exception:
            return None

def get_llm_provider() -> LLMProvider:
    if settings.llm_provider.lower() == "openai":
        return OpenAIProvider()
    elif settings.llm_provider.lower() == "anthropic":
        return AnthropicProvider()
    elif settings.llm_provider.lower() == "local":
        return LocalLLMProvider()
    else:
        raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")