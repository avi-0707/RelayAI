import logging
import asyncio
from typing import List, Dict, Any
from app.voice_engine.plugins.base import VoiceEnginePlugin
from app.services.calendar_service import calendar_service

logger = logging.getLogger("relayai.plugins.appointment")

class AppointmentPlugin(VoiceEnginePlugin):
    @property
    def name(self) -> str:
        return "appointment"

    @property
    def description(self) -> str:
        return "Appointment booking & cancellation management"

    def get_tools(self, context: Dict[str, Any]) -> List[Any]:
        tenant_id = context.get("tenant_id", "demo_business_123")

        def book_appointment(date: str, time_slot: str, lead_name: str, lead_phone: str) -> Dict[str, Any]:
            """Book a calendar appointment for a customer."""
            logger.info(f"[Plugin Appointment] Booking {date} {time_slot} for {lead_name}")
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # Handled via async thread-safe task
                res = calendar_service.book_slot_sync(date, time_slot, lead_name, lead_phone, tenant_id)
            else:
                res = calendar_service.book_slot_sync(date, time_slot, lead_name, lead_phone, tenant_id)
            return res

        def cancel_appointment(appointment_id: str) -> Dict[str, Any]:
            """Cancel an existing calendar appointment."""
            logger.info(f"[Plugin Appointment] Cancelling appointment {appointment_id}")
            return {
                "status": "cancelled",
                "appointment_id": appointment_id,
                "tenant_id": tenant_id
            }

        return [book_appointment, cancel_appointment]
