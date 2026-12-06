import asyncio
from app.services.call_service import CallService, DNC_PHONE_NUMBERS

def test_dnc_phone_blocking():
    async def _test():
        DNC_PHONE_NUMBERS.add("+919999988888")
        service = CallService(mode="live")
        res = await service.initiate_outbound_call(phone_number="+91 99999 88888")
        
        assert res["status"] == "blocked_dnc"
        assert "blocked" in res["message"].lower()
    asyncio.run(_test())

def test_call_completion_flagged_moments():
    async def _test():
        service = CallService(mode="live")
        res = await service.process_call_completion(call_id="call_test_1", lead_id="lead_1", transcript="test transcript", duration=30)
        assert res["status"] == "completed"
        assert "flagged_moments" in res["analysis"]
        assert len(res["analysis"]["flagged_moments"]) > 0
    asyncio.run(_test())
