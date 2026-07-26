import logging
from typing import Dict, Any

logger = logging.getLogger("relayai.voice_engine.event_parser")

class VapiEventParser:
    @staticmethod
    def parse_event(payload: Dict[str, Any]) -> Dict[str, Any]:
        message = payload.get("message", {})
        message_type = message.get("type", payload.get("type", "unknown"))
        call = message.get("call", payload.get("call", {}))
        metadata = call.get("metadata", {})

        event_mapping = {
            "call-started": "CALL_STARTED",
            "call.started": "CALL_STARTED",
            "transcript": "TRANSCRIPT_UPDATED",
            "assistant-message": "TRANSCRIPT_UPDATED",
            "user-message": "TRANSCRIPT_UPDATED",
            "tool-calls": "FUNCTION_CALLED",
            "function-call": "FUNCTION_CALLED",
            "transfer-started": "TRANSFER_STARTED",
            "transfer-completed": "TRANSFER_COMPLETED",
            "call-ended": "CALL_COMPLETED",
            "end-of-call-report": "CALL_COMPLETED"
        }

        relay_type = event_mapping.get(message_type, message_type.upper().replace("-", "_").replace(".", "_"))

        return {
            "type": relay_type,
            "call_id": call.get("id", payload.get("call_id", "call_vapi_101")),
            "tenant_id": metadata.get("tenant_id", "biz_demo_101"),
            "lead_id": metadata.get("lead_id"),
            "transcript": message.get("transcript", payload.get("transcript", "")),
            "recording_url": call.get("recordingUrl"),
            "raw_message_type": message_type,
            "raw_payload": payload
        }
