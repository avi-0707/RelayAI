import asyncio
import hmac
import hashlib
import time
from app.services.billing_service import billing_service, USAGE_STORE, SUBSCRIPTION_STORE
from app.services.call_service import CallService
from app.core.tenant import set_current_tenant_id

def test_demo_mode_quota_bypass():
    async def _test():
        set_current_tenant_id("tenant_demo_test")
        service = CallService(mode="demo")
        
        # Max out tenant usage manually to 1,000,000 seconds
        USAGE_STORE["tenant_demo_test"] = 1000000
        
        # In DEMO mode, call MUST STILL BE ALLOWED (returns allowed=True)
        res = await service.initiate_outbound_call(phone_number="+919876543210")
        assert res["status"] != "quota_exceeded"
        assert res["mode"] == "demo"
    asyncio.run(_test())

def test_live_mode_quota_enforcement():
    async def _test():
        tenant_id = "tenant_live_quota_test"
        set_current_tenant_id(tenant_id)
        service = CallService(mode="live")
        
        # Max out starter plan (100 min = 6000 sec)
        USAGE_STORE[tenant_id] = 6001
        
        # In LIVE mode, call MUST BE BLOCKED with 402 / quota_exceeded
        res = await service.initiate_outbound_call(phone_number="+919876543210")
        assert res["status"] == "quota_exceeded"
        assert res["http_status"] == 402
        assert res["remaining_seconds"] == 0
    asyncio.run(_test())

def test_stripe_signature_verification():
    secret = "whsec_test_secret_123"
    payload = b'{"type": "checkout.session.completed"}'
    t = str(int(time.time()))
    signed_payload = f"{t}.".encode("utf-8") + payload
    v1_sig = hmac.new(secret.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()
    valid_header = f"t={t},v1={v1_sig}"

    # Valid signature check
    assert billing_service.verify_stripe_signature(payload, valid_header, secret) == True

    # Invalid signature check (tampered header)
    invalid_header = f"t={t},v1=invalid_signature_hash"
    assert billing_service.verify_stripe_signature(payload, invalid_header, secret) == False
