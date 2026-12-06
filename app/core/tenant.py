import contextvars
from typing import Optional
from fastapi import Request
from app.core.security import decode_token

_current_tenant_id: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar("current_tenant_id", default="biz_demo_101")
_current_user_id: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar("current_user_id", default=None)

def set_current_tenant_id(tenant_id: Optional[str]) -> None:
    _current_tenant_id.set(tenant_id or "biz_demo_101")

def get_current_tenant_id() -> str:
    return _current_tenant_id.get() or "biz_demo_101"

def set_current_user_id(user_id: Optional[str]) -> None:
    _current_user_id.set(user_id)

def get_current_user_id() -> Optional[str]:
    return _current_user_id.get()

async def resolve_tenant_from_request(request: Request) -> str:
    # 1. Check Authorization Bearer header
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
        try:
            payload = decode_token(token)
            tenant_id = payload.get("business_id")
            user_id = payload.get("sub")
            if tenant_id:
                set_current_tenant_id(tenant_id)
                set_current_user_id(user_id)
                return tenant_id
        except Exception:
            pass

    # 2. Check X-Tenant-ID header
    header_tenant = request.headers.get("X-Tenant-ID")
    if header_tenant:
        set_current_tenant_id(header_tenant)
        return header_tenant

    # 3. Default fallback for tenant isolation safety
    set_current_tenant_id("biz_demo_101")
    return "biz_demo_101"
