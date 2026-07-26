import uuid
from typing import Dict, Any
from app.providers.crm.base import CRMProvider

class HubSpotProvider(CRMProvider):
    async def sync_lead(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "crm_id": f"hs_{uuid.uuid4().hex[:10]}",
            "provider": "hubspot",
            "synced": True
        }

    async def sync_call_activity(self, lead_id: str, call_data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "activity_id": f"hs_act_{uuid.uuid4().hex[:10]}",
            "status": "synced"
        }
