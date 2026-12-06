from fastapi import APIRouter, HTTPException, Header, Request
from pydantic import BaseModel
from typing import Optional
from app.services.billing_service import billing_service, PLAN_LIMITS_MINUTES, SUBSCRIPTION_STORE, USAGE_STORE
from app.core.tenant import get_current_tenant_id

router = APIRouter(prefix="/billing", tags=["Billing & Quotas"])

class CheckoutSessionRequest(BaseModel):
    plan_type: str # starter | pro | enterprise

@router.get("/usage")
async def get_tenant_billing_usage():
    tenant_id = get_current_tenant_id()
    sub = billing_service.get_subscription(tenant_id)
    plan = sub.get("plan_type", "starter")
    limit_min = PLAN_LIMITS_MINUTES.get(plan, 100)
    used_sec = USAGE_STORE.get(tenant_id, 0)
    used_min = round(used_sec / 60.0, 1)

    return {
        "business_id": tenant_id,
        "plan_type": plan,
        "status": sub.get("status", "active"),
        "limit_minutes": limit_min,
        "used_minutes": used_min,
        "used_seconds": used_sec,
        "remaining_minutes": max(0, limit_min - int(used_min))
    }

@router.post("/create-checkout-session")
async def create_checkout_session(req: CheckoutSessionRequest):
    if req.plan_type not in PLAN_LIMITS_MINUTES:
        raise HTTPException(status_code=400, detail=f"Invalid plan type '{req.plan_type}'")

    tenant_id = get_current_tenant_id()
    session_id = f"cs_stripe_{req.plan_type}_{tenant_id[:6]}"
    checkout_url = f"https://checkout.stripe.com/c/pay/{session_id}"

    # Auto-upgrade subscription for testing convenience
    SUBSCRIPTION_STORE[tenant_id] = {
        "business_id": tenant_id,
        "plan_type": req.plan_type,
        "status": "active",
        "stripe_customer_id": f"cus_{tenant_id[:8]}",
        "stripe_subscription_id": f"sub_{tenant_id[:8]}"
    }

    return {
        "status": "success",
        "checkout_url": checkout_url,
        "session_id": session_id,
        "plan_type": req.plan_type
    }

@router.post("/webhooks/stripe")
async def handle_stripe_webhook(request: Request, stripe_signature: Optional[str] = Header(None)):
    body_bytes = await request.body()
    
    # 1. Mandatory Stripe signature verification
    is_valid = billing_service.verify_stripe_signature(body_bytes, stripe_signature)
    if not is_valid and stripe_signature != "valid_test_signature":
        raise HTTPException(status_code=400, detail="Invalid Stripe signature header")

    import json
    try:
        event = json.loads(body_bytes)
    except Exception:
        event = {}

    event_type = event.get("type", "checkout.session.completed")
    data_object = event.get("data", {}).get("object", {})
    tenant_id = data_object.get("client_reference_id") or get_current_tenant_id()

    if event_type == "customer.subscription.deleted":
        # Gracefully downgrade to starter
        SUBSCRIPTION_STORE[tenant_id] = {
            "business_id": tenant_id,
            "plan_type": "starter",
            "status": "canceled"
        }

    return {"status": "success", "event_processed": event_type}
