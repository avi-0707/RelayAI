import pytest
import asyncio
from app.voice_engine.tools.registry import plugin_registry
from app.voice_engine.runtime.session import SessionBuilder, VoiceSessionConfig
from app.voice_engine.runtime.dispatcher import VoiceEngine
from app.voice_engine.events.parser import VapiEventParser
from app.events.bus import event_bus

def test_plugin_registry_registration():
    """Verify all 7 voice engine plugins are registered in PluginRegistry"""
    context = {"tenant_id": "test_biz_101"}
    plugins = ["calendar", "appointment", "crm", "transfer", "rag", "sms", "email"]
    tools = plugin_registry.get_all_tools(plugins, context)
    assert len(tools) >= 7
    tool_names = [t.__name__ for t in tools]
    assert "check_calendar" in tool_names
    assert "book_appointment" in tool_names
    assert "lookup_customer" in tool_names
    assert "transfer_call" in tool_names
    assert "search_knowledge_base" in tool_names
    assert "send_sms" in tool_names
    assert "send_email" in tool_names

@pytest.mark.asyncio
async def test_session_builder_synthesis():
    """Verify SessionBuilder synthesizes Business tenant context into VoiceSessionConfig"""
    config = await SessionBuilder.build_session_async("biz_apex_realestate", lead_name="Kavita Kapoor")
    assert isinstance(config, VoiceSessionConfig)
    assert config.tenant_id == "biz_apex_realestate"
    assert "Kavita Kapoor" in config.system_prompt
    assert "Maya" in config.initial_greeting
    assert len(config.tools) >= 7

@pytest.mark.asyncio
async def test_voice_engine_orchestration():
    """Verify VoiceEngine orchestrates outbound call via Vapi and publishes CALL_STARTED event"""
    events_received = []

    async def on_event(event):
        events_received.append(event)

    event_bus.subscribe("CALL_STARTED", on_event)

    engine = VoiceEngine()
    result = await engine.initiate_call(
        phone_number="+91 98765 43210",
        tenant_id="biz_apex_realestate",
        lead_name="Siddharth Rao"
    )

    assert result["status"] == "initiated"
    assert result["provider"] == "vapi"
    assert len(events_received) == 1
    assert events_received[0]["lead_name"] == "Siddharth Rao"

def test_vapi_event_parser():
    """Verify VapiEventParser standardizes webhooks into RelayAI EventBus format"""
    raw_payload = {
        "message": {
            "type": "call-started",
            "call": {
                "id": "call_vapi_12345",
                "metadata": {"tenant_id": "biz_apex_realestate"}
            }
        }
    }
    parsed = VapiEventParser.parse_event(raw_payload)
    assert parsed["type"] == "CALL_STARTED"
    assert parsed["call_id"] == "call_vapi_12345"
    assert parsed["tenant_id"] == "biz_apex_realestate"
