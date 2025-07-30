# Google Calendar MCP System

A complete Model Control Protocol (MCP) implementation for Google Calendar automation with AI assistant capabilities.

## Architecture

```
python-fastapi/
├── mcp_server/          # FastAPI-based MCP server
│   ├── app/
│   │   ├── api/         # REST API endpoints
│   │   ├── core/        # Configuration
│   │   ├── schemas/     # Pydantic models
│   │   └── services/    # Business logic & MCP tools
│   ├── main.py          # Server entry point
│   └── requirements.txt # Server dependencies
├── mcp_client/          # AI client with LLM integration
│   ├── src/
│   │   ├── llm_providers.py      # OpenAI/Anthropic integration
│   │   ├── mcp_client.py         # MCP server communication
│   │   └── conversation_manager.py # AI conversation logic
│   ├── config/
│   │   └── settings.py   # Client configuration
│   ├── main.py          # Client CLI entry point
│   └── requirements.txt # Client dependencies
└── README.md
```

## Flow

1. **User** → Prompt to MCP Client CLI
2. **MCP Client** → Analyzes prompt with LLM (OpenAI/Anthropic)
3. **LLM** → Decides which MCP tools to call
4. **MCP Client** → Calls appropriate tools on MCP Server
5. **MCP Server** → Executes calendar operations via Google Calendar API
6. **LLM** → Processes tool results and generates natural response
7. **User** ← Receives natural language response

## Setup

### 1. MCP Server Setup

```bash
cd mcp_server
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure Google Calendar API
cp .env.example .env
# Edit .env with your Google credentials

# Run server
uvicorn main:app --reload
```

### 2. MCP Client Setup

```bash
cd mcp_client
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure LLM API
cp .env.example .env
# Edit .env with your OpenAI or Anthropic API key

# Run client
python main.py
```

## Configuration

### MCP Server (.env)
```
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/callback
```

### MCP Client (.env)
```
# Choose your LLM provider
LLM_PROVIDER=openai  # or anthropic
OPENAI_API_KEY=your_openai_key  # if using OpenAI
ANTHROPIC_API_KEY=your_anthropic_key  # if using Anthropic
LLM_MODEL=gpt-4-turbo-preview  # or claude-3-sonnet-20240229

# MCP Server connection
MCP_SERVER_URL=http://localhost:8000
```

## Usage

### Server (runs on port 8000)
- REST APIs: `http://localhost:8000/docs`
- MCP tools: `http://localhost:8000/mcp/tools`
- Health check: `http://localhost:8000/health`

### Client CLI
```bash
python main.py

# Example conversations:
You: List my calendars
AI: I'll check your Google calendars for you...

You: Create a meeting for tomorrow 2pm about project review
AI: I've created a meeting for tomorrow at 2pm titled "Project Review"...

You: Show me today's events
AI: Here are your events for today: [lists events]
```

## Available MCP Tools

1. **list_calendars** - List all accessible Google Calendars
2. **list_events** - List events from a calendar
3. **create_event** - Create new calendar event
4. **update_event** - Update existing event
5. **delete_event** - Delete calendar event
6. **get_event** - Get specific event details

## Features

- **Dual LLM Support**: OpenAI GPT-4 or Anthropic Claude
- **Natural Conversations**: AI understands calendar requests in plain English
- **Tool Auto-selection**: LLM automatically chooses appropriate tools
- **Conversation Memory**: Maintains context across interactions
- **Rich CLI**: Beautiful terminal interface with status indicators
- **Error Handling**: Graceful error handling and user feedback
- **Debug Modes**: Configurable logging for development

## CLI Commands

- `/help` - Show available commands and examples
- `/status` - Check MCP server health and available tools
- `/clear` - Clear conversation history
- `/quit` - Exit the client

## Development

### Running Tests
```bash
# Server tests
cd mcp_server
pytest tests/

# Client tests  
cd mcp_client
pytest tests/
```

### Adding New Tools
1. Add tool definition in `mcp_server/app/services/mcp_server.py`
2. Implement tool logic in appropriate service
3. Update API routes if needed
4. Client will automatically discover new tools

## Google Calendar API Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create project and enable Google Calendar API
3. Create OAuth2 credentials
4. Add redirect URI: `http://localhost:8000/auth/callback`
5. Download credentials and update `.env` files

## Notes

- This is a learning project demonstrating MCP architecture
- Server and client can run on different machines
- LLM automatically handles tool parameter validation
- Conversation history is kept in memory (consider database for production)
- Both OpenAI and Anthropic APIs require paid accounts for full functionality