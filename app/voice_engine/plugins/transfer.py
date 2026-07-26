import logging
from typing import List, Dict, Any, Optional
from app.voice_engine.plugins.base import VoiceEnginePlugin

logger = logging.getLogger("relayai.plugins.transfer")

class TransferPlugin(VoiceEnginePlugin):
    @property
    def name(self) -> str:
        return "transfer"

    @property
    def description(self) -> str:
        return "Call transfer to human manager or external phone number"

    def get_tools(self, context: Dict[str, Any]) -> List[Any]:
        default_transfer_number = context.get("transfer_number", "+18005550199")

        def transfer_call(destination: Optional[str] = None) -> Dict[str, Any]:
            """Transfer the active call to a human support agent or destination number."""
            target = destination or default_transfer_number
            logger.info(f"[Plugin Transfer] Initiating transfer to {target}")
            return {
                "status": "transfer_initiated",
                "destination": target,
                "play_dialtone": False
            }

        return [transfer_call]
