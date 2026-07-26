import logging
from typing import Dict, Any, Optional
from app.voice_engine.runtime.session import SessionBuilder, VoiceSessionConfig
from app.voice_engine.providers.vapi import VapiVoiceProvider
from app.events.bus import event_bus

logger = logging.getLogger("relayai.voice_engine.orchestrator")

class VoiceEngine:
    def __init__(self, provider: Optional[VapiVoiceProvider] = None):
        self.provider = provider or VapiVoiceProvider()

    async def initiate_call(self, phone_number: str, tenant_id: str, lead_name: str = "Valued Customer", metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Top-Level Voice Engine Call Orchestrator.
        1. Synthesizes tenant Business session config (SessionBuilder).
        2. Dispatches call to VapiVoiceProvider.
        3. Publishes CALL_STARTED event to EventBus.
        """
        logger.info(f"[VoiceEngine] Initiating call to {phone_number} for tenant: {tenant_id}")

        # 1. Synthesize session configuration dynamically
        session_config: VoiceSessionConfig = await SessionBuilder.build_session_async(
            tenant_id=tenant_id,
            lead_name=lead_name,
            query_hint="pricing and booking"
        )

        call_meta = metadata or {}
        call_meta.update({
            "tenant_id": tenant_id,
            "lead_name": lead_name,
            "session_config": session_config.model_dump(exclude={"tools"})
        })

        # 2. Dispatch outbound call via voice provider
        result = await self.provider.make_outbound_call(
            phone_number=phone_number,
            assistant_id=session_config.tenant_id,
            metadata=call_meta
        )

        # 3. Publish CALL_STARTED event to EventBus
        await event_bus.publish("CALL_STARTED", {
            "event_type": "CALL_STARTED",
            "call_id": result.get("id"),
            "tenant_id": tenant_id,
            "lead_name": lead_name,
            "phone_number": phone_number,
            "provider": "vapi"
        })

        return {
            "status": "initiated",
            "call_id": result.get("id"),
            "provider": "vapi",
            "session_config": session_config.model_dump(exclude={"tools"}),
            "provider_result": result
        }

# Global singleton VoiceEngine instance
voice_engine = VoiceEngine()
