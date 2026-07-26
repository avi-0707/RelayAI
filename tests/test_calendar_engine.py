import asyncio
from app.services.calendar_service import CalendarService
from app.providers.calendar.google import GoogleCalendarProvider, OAuthTokenExpiredError
from app.core.tenant import set_current_tenant_id

def test_double_booking_conflict_prevention():
    async def _test():
        set_current_tenant_id("tenant_cal_test")
        service = CalendarService(mode="demo")
        slot_time = "2026-07-30 10:00 AM"

        # First booking succeeds
        res1 = await service.book_appointment(lead_id="lead_1", date_time_str=slot_time)
        assert res1["status"] == "success"

        # Concurrent second booking for identical slot MUST FAIL with status="conflict"
        res2 = await service.book_appointment(lead_id="lead_2", date_time_str=slot_time)
        assert res2["status"] == "conflict"
        assert res2["error"] == "SlotAlreadyBooked"
    asyncio.run(_test())

def test_oauth_token_expiry_handling():
    async def _test():
        # Provider initialized with invalid OAuth token
        invalid_provider = GoogleCalendarProvider(is_token_valid=False)
        try:
            await invalid_provider.check_availability("2026-07-30")
            assert False, "Should have raised OAuthTokenExpiredError"
        except OAuthTokenExpiredError as e:
            assert "expired or revoked" in str(e)
    asyncio.run(_test())
