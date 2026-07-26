import logging
from typing import List, Dict, Any
from app.voice_engine.plugins.base import VoiceEnginePlugin

logger = logging.getLogger("relayai.plugins.email")

class EmailPlugin(VoiceEnginePlugin):
    @property
    def name(self) -> str:
        return "email"

    @property
    def description(self) -> str:
        return "Email dispatch & support ticket creation"

    def get_tools(self, context: Dict[str, Any]) -> List[Any]:
        tenant_id = context.get("tenant_id", "demo_business_123")

        def send_email(to_email: str, subject: str, body: str) -> Dict[str, Any]:
            """Send an email to a customer or team member."""
            logger.info(f"[Plugin Email] Send email to {to_email}: '{subject}'")
            return {
                "status": "sent",
                "to_email": to_email,
                "tenant_id": tenant_id
            }

        def create_ticket(title: str, description: str, priority: str = "medium") -> Dict[str, Any]:
            """Create a support ticket for follow-up."""
            logger.info(f"[Plugin Email] Create ticket: '{title}' ({priority})")
            return {
                "status": "ticket_created",
                "ticket_id": f"tkt_{tenant_id[:6]}_01",
                "title": title,
                "priority": priority
            }

        return [send_email, create_ticket]
