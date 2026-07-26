import logging
from typing import List, Dict, Any
from app.voice_engine.plugins.base import VoiceEnginePlugin

logger = logging.getLogger("relayai.plugins.crm")

class CRMPlugin(VoiceEnginePlugin):
    @property
    def name(self) -> str:
        return "crm"

    @property
    def description(self) -> str:
        return "CRM customer lookup, lead creation, and profile updating"

    def get_tools(self, context: Dict[str, Any]) -> List[Any]:
        tenant_id = context.get("tenant_id", "demo_business_123")

        def lookup_customer(phone: str) -> Dict[str, Any]:
            """Look up customer details by phone number."""
            logger.info(f"[Plugin CRM] Lookup customer {phone} for tenant {tenant_id}")
            return {
                "phone": phone,
                "found": True,
                "customer": {
                    "name": "Verified Customer",
                    "status": "Premium VIP",
                    "tenant_id": tenant_id
                }
            }

        def create_lead(name: str, phone: str, email: str, company: str = "") -> Dict[str, Any]:
            """Create a new lead entry in the CRM."""
            logger.info(f"[Plugin CRM] Create lead {name} ({phone})")
            return {
                "status": "created",
                "lead_id": f"crm_lead_{phone.replace('+', '')}",
                "name": name,
                "phone": phone,
                "tenant_id": tenant_id
            }

        def crm_update(lead_id: str, field: str, value: str) -> Dict[str, Any]:
            """Update a specific field on a customer lead profile."""
            logger.info(f"[Plugin CRM] Update lead {lead_id}: {field}={value}")
            return {
                "status": "updated",
                "lead_id": lead_id,
                "field": field,
                "value": value
            }

        return [lookup_customer, create_lead, crm_update]
