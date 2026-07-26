import pytest
import asyncio
from app.voice_engine.providers.vapi import VapiVoiceProvider
from app.voice_engine.events.parser import VapiEventParser
from app.voice_engine.runtime.session import SessionBuilder, VoiceSessionConfig
from app.voice_engine.runtime.dispatcher import VoiceEngine
from app.providers.factory import ProviderFactory
from app.events.bus import event_bus

def test_vapi_provider_initialization():
    """Verify VapiVoiceProvider initializes with credentials"""
    provider = VapiVoiceProvider(api_key="0452fde9-460e-41af-b993-513f45aa1b77")
    assert provider.api_key == "0452fde9-460e-41af-b993-513f45aa1b77"

def test_provider_factory_vapi():
    """Verify ProviderFactory returns VapiVoiceProvider in live mode"""
    provider = ProviderFactory.get_voice_provider(mode="live", api_key="0452fde9-460e-41af-b993-513f45aa1b77")
    assert isinstance(provider, VapiVoiceProvider)

def test_vapi_event_parser():
    """Verify VapiEventParser normalizes Vapi webhook events into RelayAI formats"""
    payload = {
        "message": {
            "type": "call-started",
            "call": {
                "id": "call_vapi_999",
                "metadata": {"tenant_id": "biz_apex_realestate"}
            }
        }
    }
    parsed = VapiEventParser.parse_event(payload)
    assert parsed["type"] == "CALL_STARTED"
    assert parsed["call_id"] == "call_vapi_999"
    assert parsed["tenant_id"] == "biz_apex_realestate"

@pytest.mark.asyncio
async def test_session_builder_vapi():
    """Verify SessionBuilder synthesizes Business context for Vapi call session"""
    config = await SessionBuilder.build_session_async("biz_apex_realestate", lead_name="Kavita Kapoor")
    assert isinstance(config, VoiceSessionConfig)
    assert config.tenant_id == "biz_apex_realestate"
    assert "Kavita Kapoor" in config.system_prompt
    assert "Maya" in config.initial_greeting
    assert len(config.tools) >= 7

@pytest.mark.asyncio
async def test_voice_engine_vapi_orchestration():
    """Verify VoiceEngine orchestrates outbound call via Vapi provider and publishes CALL_STARTED"""
    events_received = []

    async def on_event(event):
        events_received.append(event)

    event_bus.subscribe("CALL_STARTED", on_event)

    engine = VoiceEngine(provider=VapiVoiceProvider(api_key="0452fde9-460e-41af-b993-513f45aa1b77"))
    result = await engine.initiate_call(
        phone_number="+91 98765 43210",
        tenant_id="biz_apex_realestate",
        lead_name="Siddharth Rao"
    )

    assert result["status"] == "initiated"
    assert result["provider"] == "vapi"
    assert len(events_received) == 1
    assert events_received[0]["lead_name"] == "Siddharth Rao"
