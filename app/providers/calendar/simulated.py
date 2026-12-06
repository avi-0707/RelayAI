import uuid
from typing import Dict, Any, List
from app.providers.calendar.base import CalendarProvider

class SimulatedCalendarProvider(CalendarProvider):
    async def create_event(self, summary: str, start_time: str, end_time: str, attendee_email: str) -> Dict[str, Any]:
        return {
            "event_id": f"sim_gcal_{uuid.uuid4().hex[:10]}",
            "summary": summary,
            "status": "confirmed",
            "provider": "simulated_google_calendar",
            "html_link": "https://calendar.google.com/event?id=simulated_demo"
        }

    async def check_availability(self, date_str: str) -> List[str]:
        return ["10:00 AM", "02:00 PM", "04:30 PM", "06:00 PM"]
