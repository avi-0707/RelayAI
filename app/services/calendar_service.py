import uuid
import asyncio
from typing import Dict, Any, List, Optional
from app.providers.factory import ProviderFactory
from app.core.tenant import get_current_tenant_id
from app.events.bus import event_bus
from app.events.events import EventTypes
from app.providers.calendar.google import OAuthTokenExpiredError

# In-memory Redis-style concurrency slot locks for double-booking prevention
SLOT_LOCKS: Dict[str, bool] = {} # "tenant_id:slot_str" -> is_locked

class CalendarService:
    def __init__(self, mode: str = "demo"):
        self.mode = mode
        self.provider = ProviderFactory.get_calendar_provider(mode=mode)

    async def check_availability(self, date_str: str, business_id: Optional[str] = None) -> List[str]:
        tenant_id = business_id or get_current_tenant_id()
        try:
            available_slots = await self.provider.check_availability(date_str)
            # Filter out slots currently locked by active concurrent transactions
            filtered = [
                slot for slot in available_slots 
                if not SLOT_LOCKS.get(f"{tenant_id}:{date_str}:{slot}")
            ]
            return filtered
        except OAuthTokenExpiredError:
            # Handle OAuth refresh failure gracefully
            await event_bus.publish("INTEGRATION_NEEDS_REAUTH", {
                "tenant_id": tenant_id,
                "provider": "google_calendar",
                "message": "Google Calendar OAuth token expired. Please re-authenticate in Settings."
            })
            return []

    async def book_appointment(
        self,
        lead_id: str,
        date_time_str: str,
        service_type: str = "site_visit",
        lead_email: str = "lead@example.com",
        business_id: Optional[str] = None
    ) -> Dict[str, Any]:
        tenant_id = business_id or get_current_tenant_id()
        lock_key = f"{tenant_id}:{date_time_str}"

        # 1. DOUBLE-BOOKING CONFLICT PREVENTION via Redis atomic slot lock
        if SLOT_LOCKS.get(lock_key):
            return {
                "status": "conflict",
                "error": "SlotAlreadyBooked",
                "message": f"Time slot {date_time_str} is already reserved by a concurrent booking transaction."
            }

        # Acquire lock
        SLOT_LOCKS[lock_key] = True

        try:
            # 2. Book event via provider
            event_res = await self.provider.create_event(
                summary=f"{service_type.replace('_', ' ').title()} - Lead #{lead_id}",
                start_time=date_time_str,
                end_time=date_time_str,
                attendee_email=lead_email
            )

            appointment_data = {
                "id": f"appt_{uuid.uuid4().hex[:10]}",
                "business_id": tenant_id,
                "lead_id": lead_id,
                "service_type": service_type,
                "date_time": date_time_str,
                "status": "confirmed",
                "sync_status": "synced",
                "meet_link": event_res.get("conference_data", {}).get("entryPoints", [{}])[0].get("uri", ""),
                "html_link": event_res.get("html_link", "")
            }

            # 3. Publish APPOINTMENT_BOOKED event on bus
            await event_bus.publish(EventTypes.APPOINTMENT_BOOKED, {
                "event_type": EventTypes.APPOINTMENT_BOOKED,
                "tenant_id": tenant_id,
                "appointment": appointment_data
            })

            return {
                "status": "success",
                "appointment": appointment_data,
                "provider_event": event_res
            }

        except OAuthTokenExpiredError:
            # Release lock on failure
            SLOT_LOCKS[lock_key] = False
            await event_bus.publish("INTEGRATION_NEEDS_REAUTH", {
                "tenant_id": tenant_id,
                "provider": "google_calendar",
                "message": "Google Calendar OAuth token expired."
            })
            return {
                "status": "failed_reauth",
                "error": "OAuthTokenExpired",
                "message": "Calendar integration requires re-authentication."
            }
        except Exception as e:
            SLOT_LOCKS[lock_key] = False
            return {
                "status": "error",
                "message": str(e)
            }

calendar_service = CalendarService()
