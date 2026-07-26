import os
import logging
from typing import Dict, Any

logger = logging.getLogger("relayai.voice_engine.sip_outbound")

class SIPOutboundDialer:
    def __init__(self):
        self.trunk_id = os.getenv("VOBIZ_SIP_TRUNK_ID", "trunk_vobiz_01")
        self.domain = os.getenv("VOBIZ_SIP_DOMAIN", "sip.vobiz.internal")

    async def dial_participant(self, room_name: str, phone_number: str) -> Dict[str, Any]:
        """Dial out to a phone number using SIP trunk and invite to room"""
        logger.info(f"[SIPOutboundDialer] Dialing {phone_number} on trunk {self.trunk_id} for room {room_name}")
        sip_uri = f"sip:{phone_number.replace('+', '')}@{self.domain}" if "@" not in phone_number else phone_number
        return {
            "status": "dialing",
            "room_name": room_name,
            "phone_number": phone_number,
            "sip_uri": sip_uri,
            "trunk_id": self.trunk_id
        }

sip_outbound_dialer = SIPOutboundDialer()
