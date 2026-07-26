import asyncio
from app.providers.factory import ProviderFactory
from app.providers.voice.simulated import SimulatedVoiceProvider
from app.voice_engine.providers.vapi import VapiVoiceProvider
from app.providers.calendar.simulated import SimulatedCalendarProvider
from app.providers.calendar.google import GoogleCalendarProvider

def test_provider_factory_demo_mode():
    voice_p = ProviderFactory.get_voice_provider(mode="demo")
    cal_p = ProviderFactory.get_calendar_provider(mode="demo")

    assert isinstance(voice_p, SimulatedVoiceProvider)
    assert isinstance(cal_p, SimulatedCalendarProvider)

def test_provider_factory_live_mode():
    voice_p = ProviderFactory.get_voice_provider(mode="live", api_key="0452fde9-460e-41af-b993-513f45aa1b77")
    cal_p = ProviderFactory.get_calendar_provider(mode="live")

    assert isinstance(voice_p, VapiVoiceProvider)
    assert isinstance(cal_p, GoogleCalendarProvider)

def test_simulated_voice_provider_outbound():
    async def _test():
        driver = SimulatedVoiceProvider()
        res = await driver.make_outbound_call(phone_number="+91 98765 43210")
        assert res["status"] == "in_progress"
        assert res["provider"] == "simulated"
        assert "id" in res
    asyncio.run(_test())
