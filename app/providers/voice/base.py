from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class VoiceProvider(ABC):
    @abstractmethod
    async def make_outbound_call(self, phone_number: str, assistant_id: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Dispatch an outbound voice call"""
        pass

    @abstractmethod
    async def get_call_details(self, provider_call_id: str) -> Dict[str, Any]:
        """Fetch call transcript, duration, status from voice provider"""
        pass

    @abstractmethod
    async def parse_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Parse provider specific webhook payload into standardized RelayAI event format"""
        pass
