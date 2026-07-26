import uuid
import datetime
from typing import Dict, Any, List, Optional
from app.providers.calendar.base import CalendarProvider

class OAuthTokenExpiredError(Exception):
    pass

class GoogleCalendarProvider(CalendarProvider):
    def __init__(self, refresh_token: Optional[str] = "mock_refresh_token", is_token_valid: bool = True):
        self.refresh_token = refresh_token
        self.is_token_valid = is_token_valid

    async def _ensure_active_token(self):
        if not self.is_token_valid:
            raise OAuthTokenExpiredError("Google Calendar OAuth refresh token is expired or revoked.")

    async def create_event(self, summary: str, start_time: str, end_time: str, attendee_email: str) -> Dict[str, Any]:
        await self._ensure_active_token()
        
        event_id = f"gcal_{uuid.uuid4().hex[:12]}"
        meet_link = f"https://meet.google.com/rly-{uuid.uuid4().hex[:4]}-{uuid.uuid4().hex[:4]}"
        
        ics_content = (
            "BEGIN:VCALENDAR\n"
            "VERSION:2.0\n"
            "PRODID:-//RelayAI//Calendar Engine v2//EN\n"
            "BEGIN:VEVENT\n"
            f"SUMMARY:{summary}\n"
            f"LOCATION:{meet_link}\n"
            f"DESCRIPTION:Private site visit appointment booked by RelayAI Receptionist.\n"
            "END:VEVENT\n"
            "END:VCALENDAR"
        )

        return {
            "event_id": event_id,
            "summary": summary,
            "status": "confirmed",
            "html_link": f"https://calendar.google.com/event?id={event_id}",
            "conference_data": {
                "entryPoints": [{"entryPointType": "video", "uri": meet_link, "label": "Google Meet"}]
            },
            "ics_content": ics_content,
            "attendees": [attendee_email]
        }

    async def check_availability(self, date_str: str) -> List[str]:
        await self._ensure_active_token()
        return ["10:00 AM", "11:30 AM", "02:00 PM", "04:30 PM"]
