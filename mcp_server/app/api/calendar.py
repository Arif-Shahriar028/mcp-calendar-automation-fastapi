from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from app.services.calendar_service import CalendarService
from app.schemas.calendar import EventCreate, EventUpdate, EventResponse, CalendarResponse

router = APIRouter(prefix="/calendar", tags=["calendar"])
calendar_service = CalendarService()

@router.get("/calendars", response_model=List[CalendarResponse])
async def get_calendars():
    try:
        calendars = calendar_service.get_calendars()
        return calendars
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch calendars: {str(e)}")

@router.get("/events", response_model=List[EventResponse])
async def get_events(
    calendar_id: str = Query(default="primary"),
    max_results: int = Query(default=10, ge=1, le=100)
):
    try:
        events = calendar_service.get_events(calendar_id, max_results)
        return events
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch events: {str(e)}")

@router.get("/events/{event_id}", response_model=EventResponse)
async def get_event(event_id: str, calendar_id: str = Query(default="primary")):
    try:
        event = calendar_service.get_event(event_id, calendar_id)
        return event
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Event not found: {str(e)}")

@router.post("/events", response_model=EventResponse)
async def create_event(
    event_data: EventCreate,
    calendar_id: str = Query(default="primary")
):
    try:
        event = calendar_service.create_event(event_data, calendar_id)
        return event
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create event: {str(e)}")

@router.put("/events/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: str,
    event_data: EventUpdate,
    calendar_id: str = Query(default="primary")
):
    try:
        event = calendar_service.update_event(event_id, event_data, calendar_id)
        return event
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update event: {str(e)}")

@router.delete("/events/{event_id}")
async def delete_event(event_id: str, calendar_id: str = Query(default="primary")):
    try:
        success = calendar_service.delete_event(event_id, calendar_id)
        if success:
            return {"message": "Event deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Event not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete event: {str(e)}")