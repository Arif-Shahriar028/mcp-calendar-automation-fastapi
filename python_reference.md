# Python Tutorial for MCP Project

This tutorial explains all the Python concepts used in our Google Calendar MCP project.

## Table of Contents
1. [Basic Python Concepts](#basic-python-concepts)
2. [Data Structures](#data-structures)
3. [Functions and Classes](#functions-and-classes)
4. [Async Programming](#async-programming)
5. [Working with APIs](#working-with-apis)
6. [File Organization](#file-organization)
7. [Understanding Our Code](#understanding-our-code)

## Basic Python Concepts

### Variables and Basic Types
```python
# Variables - like boxes that store values
name = "John"           # String (text)
age = 25               # Integer (whole number)
height = 5.9           # Float (decimal number)
is_student = True      # Boolean (True/False)

# You can change what's in the box
age = 26  # Now age is 26
```

### Strings (Text)
```python
# Different ways to create strings
greeting = "Hello"
message = 'World'
long_text = """This is a
multi-line string"""

# String formatting (putting variables inside strings)
name = "Alice"
age = 30
sentence = f"Hi, I'm {name} and I'm {age} years old"
# Result: "Hi, I'm Alice and I'm 30 years old"
```

## Data Structures

### Lists - Ordered Collections
```python
# Lists are like shopping lists - ordered collections of items
fruits = ["apple", "banana", "orange"]
numbers = [1, 2, 3, 4, 5]
mixed = ["hello", 42, True]  # Can mix different types

# Accessing items (starts counting from 0)
first_fruit = fruits[0]    # "apple"
second_fruit = fruits[1]   # "banana"

# Adding items
fruits.append("grape")     # Adds to end
fruits.insert(0, "mango")  # Adds at position 0

# Length
count = len(fruits)        # How many items
```

### Dictionaries - Key-Value Pairs
```python
# Dictionaries are like phone books - you look up by key to get value
person = {
    "name": "John",
    "age": 30,
    "city": "New York"
}

# Accessing values
person_name = person["name"]        # "John"
person_age = person.get("age")      # 30 (safer way)

# Adding/changing values
person["email"] = "john@email.com"  # Add new key-value
person["age"] = 31                  # Change existing value

# Checking if key exists
if "email" in person:
    print("Has email!")

# Getting all keys and values
keys = person.keys()      # ["name", "age", "city", "email"]
values = person.values()  # ["John", 31, "New York", "john@email.com"]
```

### Real Example from Our Code:
```python
# This is how we store server information
server_info = {
    "name": "google-calendar-mcp",
    "version": "1.0.0", 
    "description": "Google Calendar MCP Server"
}

# Access the name
server_name = server_info["name"]  # "google-calendar-mcp"
```

## Functions and Classes

### Functions - Reusable Code Blocks
```python
# Basic function
def greet(name):
    return f"Hello, {name}!"

# Using the function
message = greet("Alice")  # "Hello, Alice!"

# Function with multiple parameters
def add_numbers(a, b):
    result = a + b
    return result

total = add_numbers(5, 3)  # 8

# Function with default values
def greet_with_title(name, title="Mr."):
    return f"Hello, {title} {name}!"

greeting1 = greet_with_title("Smith")         # "Hello, Mr. Smith!"
greeting2 = greet_with_title("Smith", "Dr.")  # "Hello, Dr. Smith!"
```

### Classes - Blueprints for Objects
```python
# Think of a class as a blueprint for making objects
class Car:
    def __init__(self, brand, color):  # Constructor - runs when creating object
        self.brand = brand             # self.brand is a property
        self.color = color
        self.speed = 0
    
    def accelerate(self):             # Method - function inside class
        self.speed += 10
        return f"{self.brand} is now going {self.speed} mph"
    
    def brake(self):
        self.speed = 0
        return f"{self.brand} has stopped"

# Creating objects from the class
my_car = Car("Toyota", "red")        # Create a Toyota car
your_car = Car("Honda", "blue")      # Create a Honda car

# Using the objects
print(my_car.brand)                  # "Toyota"
message = my_car.accelerate()        # "Toyota is now going 10 mph"
```

### Real Example from Our Code:
```python
class MCPClient:
    def __init__(self):
        self.base_url = "http://localhost:8000"  # Property
        self.timeout = 30
    
    async def get_server_info(self):             # Method
        # This method gets server information
        return {"name": "server", "version": "1.0"}

# Using our class
client = MCPClient()                    # Create an MCPClient object
info = await client.get_server_info()  # Call the method
```

## Async Programming

### Understanding Async/Await
```python
# Normal function - blocks everything until done
def slow_task():
    time.sleep(5)  # Wait 5 seconds
    return "Done!"

# Async function - can do other things while waiting
async def fast_task():
    await asyncio.sleep(5)  # Wait 5 seconds but don't block
    return "Done!"

# Using async functions
async def main():
    result = await fast_task()  # Wait for this to finish
    print(result)

# Run async function
asyncio.run(main())
```

### Why We Use Async in Our Project:
```python
# When we call APIs, we wait for responses
# Async lets us handle multiple requests at once
async def get_calendar_events():
    # This might take 2 seconds to get response from Google
    response = await call_google_api()
    return response

async def get_user_info():
    # This might take 1 second 
    response = await call_user_api()
    return response

# We can run both at the same time instead of waiting 3 seconds total
async def main():
    events, user = await asyncio.gather(
        get_calendar_events(),
        get_user_info()
    )
    # Both finish in about 2 seconds (not 3!)
```

## Working with APIs

### HTTP Requests
```python
import httpx

# GET request - ask for information
async def get_data():
    async with httpx.AsyncClient() as client:
        response = await client.get("https://api.example.com/data")
        data = response.json()  # Convert response to dictionary
        return data

# POST request - send information
async def send_data():
    data_to_send = {"name": "John", "age": 30}
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.example.com/users",
            json=data_to_send  # Send as JSON
        )
        return response.json()
```

### Real Example from Our Code:
```python
# Our MCP client talking to our MCP server
async def execute_tool(self, tool_name, arguments):
    async with httpx.AsyncClient(timeout=self.timeout) as client:
        response = await client.post(
            f"{self.base_url}/mcp/execute/{tool_name}",
            json=arguments,  # Send the arguments as JSON
            headers={"Content-Type": "application/json"}
        )
        return response.json()  # Get response as dictionary
```

## File Organization

### Imports - Using Code from Other Files
```python
# Import entire module
import os
import json
import asyncio

# Import specific things
from datetime import datetime
from typing import Dict, List, Optional

# Import from our own files
from config.settings import settings
from src.llm_providers import get_llm_provider
```

### Understanding File Structure
```
mcp_client/
├── config/
│   └── settings.py      # Configuration settings
├── src/
│   ├── llm_providers.py # LLM (AI) related code
│   ├── mcp_client.py    # Code to talk to MCP server
│   └── conversation_manager.py  # Manages conversations
└── main.py             # Main program entry point
```

## Understanding Our Code

### Configuration (settings.py)
```python
class Settings(BaseSettings):
    # Think of this as a settings panel
    openai_api_key: Optional[str] = None     # API key (can be empty)
    llm_provider: str = "openai"             # Which AI to use
    mcp_server_url: str = "http://localhost:8000"  # Where our server is
    
    class Config:
        env_file = ".env"  # Read settings from .env file

settings = Settings()  # Create settings object
```

### LLM Providers (llm_providers.py)
```python
# Abstract base class - a template other classes must follow
class LLMProvider(ABC):
    @abstractmethod  # Every child class MUST have this method
    async def chat_completion(self, messages, tools=None):
        pass  # This will be implemented by child classes

# OpenAI implementation
class OpenAIProvider(LLMProvider):
    def __init__(self):
        self.client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
    
    async def chat_completion(self, messages, tools=None):
        # Talk to OpenAI API and get response
        response = await self.client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
            tools=tools
        )
        return response

# Factory function - returns the right provider based on settings
def get_llm_provider():
    if settings.llm_provider == "openai":
        return OpenAIProvider()
    elif settings.llm_provider == "anthropic":
        return AnthropicProvider()
```

### MCP Client (mcp_client.py)
```python
class MCPClient:
    def __init__(self):
        # Set up client with server URL and timeout
        self.base_url = settings.mcp_server_url
        self.timeout = settings.mcp_server_timeout
        self._tools_cache = None  # Store tools info to avoid repeated requests
    
    async def get_available_tools(self):
        # Get list of available tools from server
        # If we already have them cached, return cache
        if self._tools_cache is None:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/mcp/tools")
                data = response.json()
                self._tools_cache = data.get("tools", [])
        
        return self._tools_cache
```

### Conversation Manager (conversation_manager.py)
```python
class ConversationManager:
    def __init__(self):
        # Set up all the components we need
        self.llm_provider = get_llm_provider()      # AI provider
        self.mcp_client = MCPClient()               # Server client
        self.conversation_history = []              # Remember past messages
        self.system_prompt = self._get_system_prompt()  # Instructions for AI
    
    async def process_message(self, user_message):
        # 1. Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        # 2. Get available tools from server
        tools = await self.mcp_client.get_available_tools()
        
        # 3. Prepare messages for AI
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.conversation_history)
        
        # 4. Ask AI what to do
        llm_response = await self.llm_provider.chat_completion(messages, tools)
        
        # 5. If AI wants to use tools, execute them
        if llm_response.get("tool_calls"):
            tool_results = await self._handle_tool_calls(llm_response["tool_calls"])
            # ... process results and get final response
        
        return final_response
```

### Main CLI (main.py)
```python
class MCPClientCLI:
    def __init__(self):
        self.conversation_manager = ConversationManager()
        self.running = True
    
    async def start(self):
        # Show welcome message
        console.print("Welcome to MCP Client!")
        
        # Main loop - keep asking for user input
        while self.running:
            user_input = Prompt.ask("You")  # Get user input
            
            if user_input.startswith('/'):
                await self.handle_command(user_input)  # Handle commands like /help
            else:
                await self.process_message(user_input)  # Process normal messages

async def main():
    client = MCPClientCLI()
    await client.start()

# Run the program
if __name__ == "__main__":
    asyncio.run(main())
```

## Common Patterns in Our Code

### Optional Types
```python
from typing import Optional

# Optional means the value can be None (empty)
def greet(name: Optional[str] = None):
    if name is None:
        return "Hello, stranger!"
    return f"Hello, {name}!"
```

### List and Dict Types
```python
from typing import List, Dict, Any

# Type hints help us know what kind of data to expect
def process_events(events: List[Dict[str, Any]]) -> str:
    # events is a list of dictionaries
    # each dictionary has string keys and any type of values
    for event in events:
        title = event["title"]  # We know this is a dictionary
        print(f"Event: {title}")
    
    return "Processed all events"
```

### Error Handling
```python
try:
    # Try to do something that might fail
    result = risky_operation()
    print(f"Success: {result}")
except Exception as e:
    # If something goes wrong, handle it
    print(f"Error occurred: {str(e)}")
    return None
```

## Key Takeaways

1. **Dictionaries** are like lookup tables - use keys to find values
2. **Lists** are ordered collections of items
3. **Classes** are blueprints for creating objects with properties and methods
4. **Async/await** lets us handle multiple tasks without blocking
5. **Type hints** help us know what kind of data functions expect
6. **Try/except** handles errors gracefully
7. **Imports** let us use code from other files