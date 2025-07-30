from typing import Dict, Any, List, Optional
from app.services.calendar_service import CalendarService
from app.core.config import settings

class MCPCalendarServer:
    def __init__(self):
        self.calendar_service = CalendarService()
        self.server_info = {
            "name": settings.mcp_server_name,
            "version": settings.mcp_version,
            "description": "Google Calendar MCP Server for automation tasks"
        }
        self.tools = self._register_tools()
    
    def _register_tools(self) -> Dict[str, Dict[str, Any]]:
        return {
            "list_calendars": {
                "name": "list_calendars",
                "description": "List all accessible Google Calendars",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            "list_events": {
                "name": "list_events",
                "description": "List events from a calendar",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "calendar_id": {
                            "type": "string",
                            "description": "Calendar ID (default: 'primary')",
                            "default": "primary"
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Maximum number of events to return (1-100)",
                            "minimum": 1,
                            "maximum": 100,
                            "default": 10
                        }
                    },
                    "required": []
                }
            },
            "create_event": {
                "name": "create_event",
                "description": "Create a new calendar event",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "summary": {
                            "type": "string",
                            "description": "Event title/summary"
                        },
                        "description": {
                            "type": "string",
                            "description": "Event description (optional)"
                        },
                        "start_time": {
                            "type": "string",
                            "format": "date-time",
                            "description": "Event start time in ISO format"
                        },
                        "end_time": {
                            "type": "string",
                            "format": "date-time",
                            "description": "Event end time in ISO format"
                        },
                        "timezone": {
                            "type": "string",
                            "description": "Event timezone (default: 'UTC')",
                            "default": "UTC"
                        },
                        "calendar_id": {
                            "type": "string",
                            "description": "Calendar ID (default: 'primary')",
                            "default": "primary"
                        },
                        "attendees": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of attendee email addresses (optional)"
                        }
                    },
                    "required": ["summary", "start_time", "end_time"]
                }
            },
            "update_event": {
                "name": "update_event",
                "description": "Update an existing calendar event",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "event_id": {
                            "type": "string",
                            "description": "Event ID to update"
                        },
                        "calendar_id": {
                            "type": "string",
                            "description": "Calendar ID (default: 'primary')",
                            "default": "primary"
                        },
                        "summary": {
                            "type": "string",
                            "description": "Event title/summary (optional)"
                        },
                        "description": {
                            "type": "string",
                            "description": "Event description (optional)"
                        },
                        "start_time": {
                            "type": "string",
                            "format": "date-time",
                            "description": "Event start time in ISO format (optional)"
                        },
                        "end_time": {
                            "type": "string",
                            "format": "date-time",
                            "description": "Event end time in ISO format (optional)"
                        },
                        "timezone": {
                            "type": "string",
                            "description": "Event timezone (optional)"
                        },
                        "attendees": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of attendee email addresses (optional)"
                        }
                    },
                    "required": ["event_id"]
                }
            },
            "delete_event": {
                "name": "delete_event",
                "description": "Delete a calendar event",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "event_id": {
                            "type": "string",
                            "description": "Event ID to delete"
                        },
                        "calendar_id": {
                            "type": "string",
                            "description": "Calendar ID (default: 'primary')",
                            "default": "primary"
                        }
                    },
                    "required": ["event_id"]
                }
            },
            "get_event": {
                "name": "get_event",
                "description": "Get details of a specific calendar event",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "event_id": {
                            "type": "string",
                            "description": "Event ID to retrieve"
                        },
                        "calendar_id": {
                            "type": "string",
                            "description": "Calendar ID (default: 'primary')",
                            "default": "primary"
                        }
                    },
                    "required": ["event_id"]
                }
            }
        }
    
    def get_server_info(self) -> Dict[str, Any]:
        return self.server_info
    
    def get_available_tools(self) -> List[Dict[str, Any]]:
        return list(self.tools.values())
    
    async def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if tool_name == "list_calendars":
                calendars = self.calendar_service.get_calendars()
                return {
                    "success": True,
                    "data": calendars,
                    "message": f"Found {len(calendars)} calendars"
                }
            
            elif tool_name == "list_events":
                calendar_id = arguments.get("calendar_id", "primary")
                max_results = arguments.get("max_results", 10)
                events = self.calendar_service.get_events(calendar_id, max_results)
                return {
                    "success": True,
                    "data": events,
                    "message": f"Found {len(events)} events"
                }
            
            elif tool_name == "create_event":
                from app.schemas.calendar import EventCreate
                from datetime import datetime
                
                event_data = EventCreate(
                    summary=arguments["summary"],
                    description=arguments.get("description"),
                    start_time=datetime.fromisoformat(arguments["start_time"].replace('Z', '+00:00')),
                    end_time=datetime.fromisoformat(arguments["end_time"].replace('Z', '+00:00')),
                    timezone=arguments.get("timezone", "UTC"),
                    attendees=arguments.get("attendees")
                )
                calendar_id = arguments.get("calendar_id", "primary")
                event = self.calendar_service.create_event(event_data, calendar_id)
                return {
                    "success": True,
                    "data": event,
                    "message": "Event created successfully"
                }
            
            elif tool_name == "update_event":
                from app.schemas.calendar import EventUpdate
                from datetime import datetime
                
                event_data = EventUpdate()
                if "summary" in arguments:
                    event_data.summary = arguments["summary"]
                if "description" in arguments:
                    event_data.description = arguments["description"]
                if "start_time" in arguments:
                    event_data.start_time = datetime.fromisoformat(arguments["start_time"].replace('Z', '+00:00'))
                if "end_time" in arguments:
                    event_data.end_time = datetime.fromisoformat(arguments["end_time"].replace('Z', '+00:00'))
                if "timezone" in arguments:
                    event_data.timezone = arguments["timezone"]
                if "attendees" in arguments:
                    event_data.attendees = arguments["attendees"]
                
                event_id = arguments["event_id"]
                calendar_id = arguments.get("calendar_id", "primary")
                event = self.calendar_service.update_event(event_id, event_data, calendar_id)
                return {
                    "success": True,
                    "data": event,
                    "message": "Event updated successfully"
                }
            
            elif tool_name == "delete_event":
                event_id = arguments["event_id"]
                calendar_id = arguments.get("calendar_id", "primary")
                success = self.calendar_service.delete_event(event_id, calendar_id)
                return {
                    "success": success,
                    "data": None,
                    "message": "Event deleted successfully" if success else "Failed to delete event"
                }
            
            elif tool_name == "get_event":
                event_id = arguments["event_id"]
                calendar_id = arguments.get("calendar_id", "primary")
                event = self.calendar_service.get_event(event_id, calendar_id)
                return {
                    "success": True,
                    "data": event,
                    "message": "Event retrieved successfully"
                }
            
            else:
                return {
                    "success": False,
                    "data": None,
                    "message": f"Unknown tool: {tool_name}"
                }
        
        except Exception as e:
            return {
                "success": False,
                "data": None,
                "message": f"Error executing {tool_name}: {str(e)}"
            }