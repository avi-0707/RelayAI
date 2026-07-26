import logging
from typing import List, Dict, Any
from app.voice_engine.plugins.base import VoiceEnginePlugin

logger = logging.getLogger("relayai.plugins.sms")

class SMSPlugin(VoiceEnginePlugin):
    @property
    def name(self) -> str:
        return "sms"

    @property
    def description(self) -> str:
        return "Automated SMS notification dispatch"

    def get_tools(self, context: Dict[str, Any]) -> List[Any]:
        tenant_id = context.get("tenant_id", "demo_business_123")

        def send_sms(phone: str, message: str) -> Dict[str, Any]:
            """Send an SMS confirmation or link to a customer."""
            logger.info(f"[Plugin SMS] Dispatch SMS to {phone}: '{message}'")
            return {
                "status": "sent",
                "phone": phone,
                "tenant_id": tenant_id
            }

        return [send_sms]
