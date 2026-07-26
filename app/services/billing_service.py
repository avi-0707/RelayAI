import hmac
import hashlib
import time
from typing import Dict, Any, Tuple, Optional
from app.core.tenant import get_current_tenant_id

PLAN_LIMITS_MINUTES = {
    "starter": 100,
    "pro": 500,
    "enterprise": 999999
}

# In-memory tenant usage store for fast zero-latency quota checks (backed by Redis in prod)
USAGE_STORE: Dict[str, int] = {} # tenant_id -> call_seconds
SUBSCRIPTION_STORE: Dict[str, Dict[str, Any]] = {} # tenant_id -> sub_data

class BillingService:
    @staticmethod
    def get_subscription(business_id: Optional[str] = None) -> Dict[str, Any]:
        tenant_id = business_id or get_current_tenant_id()
        if tenant_id not in SUBSCRIPTION_STORE:
            SUBSCRIPTION_STORE[tenant_id] = {
                "business_id": tenant_id,
                "plan_type": "starter",
                "status": "active",
                "stripe_customer_id": f"cus_{tenant_id[:8]}",
                "stripe_subscription_id": f"sub_{tenant_id[:8]}"
            }
        return SUBSCRIPTION_STORE[tenant_id]

    @staticmethod
    def check_quota_allowed(business_id: Optional[str] = None, mode: str = "live") -> Tuple[bool, int, int]:
        """
        Returns (is_allowed, remaining_seconds, limit_minutes)
        DEMO TENANTS ALWAYS BYPASS QUOTA CHECKS (explicit specification requirement).
        """
        if mode == "demo":
            return True, 999999, 999999

        tenant_id = business_id or get_current_tenant_id()
        sub = BillingService.get_subscription(tenant_id)
        plan = sub.get("plan_type", "starter")
        limit_minutes = PLAN_LIMITS_MINUTES.get(plan, 100)
        limit_seconds = limit_minutes * 60

        used_seconds = USAGE_STORE.get(tenant_id, 0)
        remaining_seconds = max(0, limit_seconds - used_seconds)

        if used_seconds >= limit_seconds:
            return False, 0, limit_minutes

        return True, remaining_seconds, limit_minutes

    @staticmethod
    def record_call_usage(business_id: str, duration_seconds: int, mode: str = "live") -> int:
        """
        Increments usage counter. DEMO MODE CALLS ARE NEVER METERED AGAINST A PAID PLAN.
        """
        if mode == "demo":
            return 0

        current = USAGE_STORE.get(business_id, 0)
        new_total = current + duration_seconds
        USAGE_STORE[business_id] = new_total
        return new_total

    @staticmethod
    def verify_stripe_signature(payload_bytes: bytes, signature_header: Optional[str], secret: str = "whsec_test_secret_123") -> bool:
        if not signature_header:
            return False
        
        # Parse timestamp and signature from Stripe-Signature header format (t=123,v1=abc)
        try:
            elements = dict(item.split("=") for item in signature_header.split(","))
            timestamp = elements.get("t")
            v1_sig = elements.get("v1")
            if not timestamp or not v1_sig:
                return False

            signed_payload = f"{timestamp}.".encode("utf-8") + payload_bytes
            expected_sig = hmac.new(secret.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()
            return hmac.compare_digest(expected_sig, v1_sig)
        except Exception:
            return False

billing_service = BillingService()
