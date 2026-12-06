import logging
from typing import List, Dict, Any
from app.voice_engine.plugins.base import VoiceEnginePlugin
from app.services.calendar_service import calendar_service

logger = logging.getLogger("relayai.plugins.calendar")

class CalendarPlugin(VoiceEnginePlugin):
    @property
    def name(self) -> str:
        return "calendar"

    @property
    def description(self) -> str:
        return "Google Calendar slot checking & availability lock"

    def get_tools(self, context: Dict[str, Any]) -> List[Any]:
        tenant_id = context.get("tenant_id", "demo_business_123")

        def check_calendar(date: str, time_slot: str) -> Dict[str, Any]:
            """Check if a calendar slot is available for booking."""
            logger.info(f"[Plugin Calendar] Checking slot {date} {time_slot} for tenant {tenant_id}")
            available = calendar_service.is_slot_available(date, time_slot, tenant_id)
            return {
                "date": date,
                "time_slot": time_slot,
                "available": available,
                "tenant_id": tenant_id
            }

        return [check_calendar]
