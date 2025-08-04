import asyncio
import sys
import os
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.conversation_manager import ConversationManager

console = Console()

class MCPClientCLI:
    def __init__(self):
        self.conversation_manager = ConversationManager()
        self.running = True
    
    async def start(self):
        """Start the MCP client CLI"""
        console.print(Panel.fit(
            "[bold blue]Google Calendar MCP Client[/bold blue]\n"
            "AI Assistant with Calendar Management Tools\n\n"
            "[dim]Commands: /help, /status, /clear, /quit[/dim]",
            border_style="blue"
        ))
        
        # Check server status
        await self.show_status()
        
        while self.running:
            try:
                user_input = Prompt.ask("\n[bold green]You[/bold green]")
                
                if user_input.startswith('/'):
                    await self.handle_command(user_input)
                elif user_input.strip():
                    await self.process_message(user_input)
                    
            except KeyboardInterrupt:
                console.print("\n[yellow]Goodbye! 👋[/yellow]")
                break
            except Exception as e:
                console.print(f"[red]Error: {str(e)}[/red]")
    
    async def handle_command(self, command: str):
        """Handle CLI commands"""
        cmd = command.lower().strip()
        
        if cmd == "/help":
            self.show_help()
        elif cmd == "/status":
            await self.show_status()
        elif cmd == "/clear":
            self.conversation_manager.clear_history()
            console.print("[yellow]Conversation history cleared![/yellow]")
        elif cmd == "/quit" or cmd == "/exit":
            console.print("[yellow]Goodbye! 👋[/yellow]")
            self.running = False
        else:
            console.print(f"[red]Unknown command: {command}[/red]")
            self.show_help()
    
    async def process_message(self, message: str):
        """Process user message"""
        console.print(f"\n[dim]Processing...[/dim]")
        
        try:
            response = await self.conversation_manager.process_message(message)
            
            console.print(Panel(
                response,
                title="[bold blue]AI Assistant[/bold blue]",
                border_style="blue",
                padding=(1, 2)
            ))
            
        except Exception as e:
            console.print(Panel(
                f"[red]Error: {str(e)}[/red]",
                title="[bold red]Error[/bold red]",
                border_style="red"
            ))
    
    def show_help(self):
        """Show help information"""
        help_text = """
[bold]Available Commands:[/bold]
  /help     - Show this help message
  /status   - Check MCP server status and available tools
  /clear    - Clear conversation history
  /quit     - Exit the client

[bold]Example Calendar Queries:[/bold]
  • "List my calendars"
  • "Show me today's events"
  • "Create a meeting for tomorrow 2pm about project review"
  • "Update the meeting at 3pm today to 4pm"
  • "Delete the event with ID xyz123"

[bold]How it works:[/bold]
  1. Type your calendar-related request
  2. The AI will analyze your request
  3. If needed, it will use calendar tools automatically
  4. You'll get a natural language response
"""
        console.print(Panel(help_text, title="[bold]Help[/bold]", border_style="cyan"))
    
    async def show_status(self):
        """Show server status"""
        try:
            status = await self.conversation_manager.get_server_status()
            
            table = Table(title="MCP Server Status")
            table.add_column("Property", style="cyan")
            table.add_column("Value", style="green" if status["healthy"] else "red")
            
            table.add_row("Server Health", "✅ Healthy" if status["healthy"] else "❌ Unhealthy")
            
            if status["healthy"] and status["server_info"]:
                table.add_row("Server Name", status["server_info"].get("name", "N/A"))
                table.add_row("Version", status["server_info"].get("version", "N/A"))
                table.add_row("Available Tools", str(status["available_tools"]))
                
                if status["tools"]:
                    table.add_row("Tool Names", ", ".join(status["tools"]))
            else:
                table.add_row("Error", status.get("error", "Server unreachable"))
            
            console.print(table)
            
        except Exception as e:
            console.print(f"[red]Failed to get server status: {str(e)}[/red]")

async def main():
    """Main entry point"""
    client = MCPClientCLI()
    await client.start()

if __name__ == "__main__":
    asyncio.run(main())