import os
from typing import Optional
from app.providers.voice.base import VoiceProvider
from app.providers.voice.simulated import SimulatedVoiceProvider
from app.voice_engine.providers.vapi import VapiVoiceProvider
from app.providers.calendar.base import CalendarProvider
from app.providers.calendar.simulated import SimulatedCalendarProvider
from app.providers.calendar.google import GoogleCalendarProvider
from app.providers.crm.base import CRMProvider
from app.providers.crm.simulated import SimulatedCRMProvider
from app.providers.crm.hubspot import HubSpotProvider
from app.providers.embedding.base import EmbeddingProvider
from app.providers.embedding.gemini import GeminiEmbeddingProvider

class ProviderFactory:
    @staticmethod
    def get_voice_provider(mode: str = "demo", api_key: Optional[str] = None) -> VoiceProvider:
        if mode == "demo":
            return SimulatedVoiceProvider()
        return VapiVoiceProvider(api_key=api_key)

    @staticmethod
    def get_calendar_provider(mode: str = "demo") -> CalendarProvider:
        if mode == "live":
            return GoogleCalendarProvider()
        return SimulatedCalendarProvider()

    @staticmethod
    def get_crm_provider(mode: str = "demo") -> CRMProvider:
        if mode == "live":
            return HubSpotProvider()
        return SimulatedCRMProvider()

    @staticmethod
    def get_embedding_provider() -> EmbeddingProvider:
        return GeminiEmbeddingProvider()
