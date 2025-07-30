from datetime import datetime
from typing import List, Optional, Dict, Any
from app.services.google_auth import GoogleAuthService
from app.schemas.calendar import EventCreate, EventUpdate

class CalendarService:
    def __init__(self):
        self.auth_service = GoogleAuthService()
    
    def get_calendars(self) -> List[Dict[str, Any]]:
        service = self.auth_service.get_calendar_service()
        calendars_result = service.calendarList().list().execute()
        calendars = calendars_result.get('items', [])
        
        return [
            {
                'id': calendar['id'],
                'summary': calendar['summary'],
                'description': calendar.get('description', ''),
                'primary': calendar.get('primary', False)
            }
            for calendar in calendars
        ]
    
    def create_event(self, event_data: EventCreate, calendar_id: str = 'primary') -> Dict[str, Any]:
        service = self.auth_service.get_calendar_service()
        
        event = {
            'summary': event_data.summary,
            'description': event_data.description,
            'start': {
                'dateTime': event_data.start_time.isoformat(),
                'timeZone': event_data.timezone,
            },
            'end': {
                'dateTime': event_data.end_time.isoformat(),
                'timeZone': event_data.timezone,
            },
        }
        
        if event_data.attendees:
            event['attendees'] = [{'email': email} for email in event_data.attendees]
        
        created_event = service.events().insert(calendarId=calendar_id, body=event).execute()
        return self._format_event(created_event)
    
    def get_events(self, calendar_id: str = 'primary', max_results: int = 10) -> List[Dict[str, Any]]:
        service = self.auth_service.get_calendar_service()
        
        now = datetime.utcnow().isoformat() + 'Z'
        events_result = service.events().list(
            calendarId=calendar_id, 
            timeMin=now,
            maxResults=max_results, 
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        events = events_result.get('items', [])
        
        return [self._format_event(event) for event in events]
    
    def get_event(self, event_id: str, calendar_id: str = 'primary') -> Dict[str, Any]:
        service = self.auth_service.get_calendar_service()
        event = service.events().get(calendarId=calendar_id, eventId=event_id).execute()
        return self._format_event(event)
    
    def update_event(self, event_id: str, event_data: EventUpdate, calendar_id: str = 'primary') -> Dict[str, Any]:
        service = self.auth_service.get_calendar_service()
        
        event = service.events().get(calendarId=calendar_id, eventId=event_id).execute()
        
        if event_data.summary:
            event['summary'] = event_data.summary
        if event_data.description:
            event['description'] = event_data.description
        if event_data.start_time:
            event['start'] = {
                'dateTime': event_data.start_time.isoformat(),
                'timeZone': event_data.timezone or event['start'].get('timeZone', 'UTC'),
            }
        if event_data.end_time:
            event['end'] = {
                'dateTime': event_data.end_time.isoformat(),
                'timeZone': event_data.timezone or event['end'].get('timeZone', 'UTC'),
            }
        if event_data.attendees:
            event['attendees'] = [{'email': email} for email in event_data.attendees]
        
        updated_event = service.events().update(calendarId=calendar_id, eventId=event_id, body=event).execute()
        return self._format_event(updated_event)
    
    def delete_event(self, event_id: str, calendar_id: str = 'primary') -> bool:
        service = self.auth_service.get_calendar_service()
        try:
            service.events().delete(calendarId=calendar_id, eventId=event_id).execute()
            return True
        except Exception:
            return False
    
    def _format_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        start = event['start'].get('dateTime', event['start'].get('date'))
        end = event['end'].get('dateTime', event['end'].get('date'))
        
        attendees = []
        if 'attendees' in event:
            attendees = [attendee.get('email', '') for attendee in event['attendees']]
        
        return {
            'id': event['id'],
            'summary': event.get('summary', ''),
            'description': event.get('description', ''),
            'start_time': start,
            'end_time': end,
            'creator': event.get('creator', {}).get('email', ''),
            'attendees': attendees,
            'html_link': event.get('htmlLink', '')
        }