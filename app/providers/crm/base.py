from abc import ABC, abstractmethod
from typing import Dict, Any

class CRMProvider(ABC):
    @abstractmethod
    async def sync_lead(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        pass

    @abstractmethod
    async def sync_call_activity(self, lead_id: str, call_data: Dict[str, Any]) -> Dict[str, Any]:
        pass
