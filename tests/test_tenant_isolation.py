import pytest
from app.core.tenant import set_current_tenant_id, get_current_tenant_id

def test_tenant_contextvar_isolation():
    set_current_tenant_id("tenant_alpha_123")
    assert get_current_tenant_id() == "tenant_alpha_123"

    set_current_tenant_id("tenant_beta_456")
    assert get_current_tenant_id() == "tenant_beta_456"

def test_default_tenant_fallback():
    set_current_tenant_id(None)
    assert get_current_tenant_id() == "biz_demo_101"
