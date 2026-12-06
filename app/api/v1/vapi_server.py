import logging
from fastapi import APIRouter, Request, HTTPException, Header
from typing import Dict, Any, Optional

from app.voice_engine.runtime.session import SessionBuilder

logger = logging.getLogger("relayai.vapi_server")
router = APIRouter(prefix="/vapi", tags=["Vapi Server"])

@router.post("/server")
async def vapi_server_endpoint(request: Request, x_vapi_secret: Optional[str] = Header(None)):
    """
    Vapi Server URL Endpoint.
    When a call arrives at the Vapi provisioned number, Vapi sends a request here.
    RelayAI builds the dynamic assistant session and returns it to Vapi.
    """
    try:
        payload: Dict[str, Any] = await request.json()
        message = payload.get("message", {})
        message_type = message.get("type")

        if message_type != "assistant-request":
            logger.warning(f"Ignored non-assistant-request message type: {message_type}")
            return {}

        call_data = message.get("call", {})
        
        # Phone number associated with the call (either the provisioned number or the customer)
        phone_number_id = call_data.get("phoneNumberId", "demo_number")
        
        # Determine the tenant based on the phone number
        tenant_id = "biz_demo_101" 
        lead_name = call_data.get("customer", {}).get("number", "Valued Lead")
        
        # Build the dynamic session using RelayAI's SessionBuilder
        logger.info(f"Generating dynamic Vapi assistant for tenant {tenant_id} (Number: {phone_number_id})")
        session_config = await SessionBuilder.build_session_async(tenant_id, lead_name=lead_name)

        # Map to Vapi's Assistant Schema
        assistant_json = {
            "assistant": {
                "name": f"RelayAI Agent - {tenant_id}",
                "model": {
                    "provider": session_config.llm_provider,
                    "model": session_config.llm_model,
                    "temperature": session_config.temperature,
                    "messages": [
                        {
                            "role": "system",
                            "content": session_config.system_prompt
                        }
                    ],
                    "tools": session_config.tools
                },
                "voice": {
                    "provider": session_config.tts_provider,
                    "voiceId": session_config.tts_voice
                },
                "firstMessage": session_config.initial_greeting,
                # Direct webhooks back to RelayAI for transcripts, tool calls, and reports
                "serverUrl": f"https://relayai.app/api/v1/webhooks/vapi"
            }
        }

        return assistant_json

    except Exception as e:
        logger.error(f"[Vapi Server Exception] Failed to construct assistant: {e}")
        return {
            "assistant": {
                "name": "RelayAI Fallback Agent",
                "model": {
                    "provider": "openai",
                    "model": "gpt-4o-mini",
                    "messages": [{"role": "system", "content": "You are a fallback assistant for RelayAI. Tell the user the system is temporarily offline."}]
                },
                "voice": {"provider": "openai", "voiceId": "alloy"},
                "firstMessage": "Hello, this is RelayAI. Our systems are currently undergoing maintenance."
            }
        }
