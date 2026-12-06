import httpx
import uuid
import logging
from typing import Dict, Any, Optional
from app.providers.voice.base import VoiceProvider
from app.core.config import settings

logger = logging.getLogger("relayai.vapi")

class VapiProvider(VoiceProvider):
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.VAPI_API_KEY
        self.base_url = "https://api.vapi.ai"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        } if self.api_key else {}

    async def sync_assistant(self, assistant_id: str, prompt: str, voice_id: str) -> Dict[str, Any]:
        """Synchronize the RelayAI prompt and voice settings directly to the Vapi Assistant."""
        if not self.api_key:
            return {"success": False, "step": "VAPI API Key", "reason": "No VAPI_API_KEY configured", "suggestion": "Add VAPI_API_KEY to .env"}
        
        payload = {
            "model": {
                "provider": "openai",
                "model": "gpt-4o-mini",
                "messages": [
                    {
                        "role": "system",
                        "content": prompt
                    }
                ]
            },
            "voice": {
                "provider": "11labs",
                "voiceId": voice_id
            }
        }

        try:
            async with httpx.AsyncClient() as client:
                res = await client.patch(f"{self.base_url}/assistant/{assistant_id}", json=payload, headers=self.headers, timeout=10.0)
                if res.status_code in [200, 201]:
                    return {"success": True, "assistant": res.json()}
                return {
                    "success": False,
                    "step": "Update Assistant",
                    "reason": f"Vapi returned {res.status_code}: {res.text}",
                    "suggestion": "Check if assistant_id is correct and belongs to the API key."
                }
        except Exception as e:
            return {"success": False, "step": "Network", "reason": str(e), "suggestion": "Check server internet connectivity."}

    async def make_outbound_call(self, phone_number: str, assistant_id: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not self.api_key:
            return {
                "success": False,
                "step": "Authentication",
                "reason": "Missing VAPI_API_KEY",
                "suggestion": "Set VAPI_API_KEY in your environment variables."
            }

        target_assistant = assistant_id or settings.VAPI_ASSISTANT_ID
        if not target_assistant:
             return {
                "success": False,
                "step": "Assistant Configuration",
                "reason": "No Assistant ID provided",
                "suggestion": "Set VAPI_ASSISTANT_ID in .env or pass it to the request."
            }

        payload: Dict[str, Any] = {
            "customer": {
                "number": phone_number
            },
            "assistantId": target_assistant,
            "metadata": metadata or {}
        }

        if settings.VAPI_PHONE_NUMBER_ID:
            payload["phoneNumberId"] = settings.VAPI_PHONE_NUMBER_ID
        else:
             return {
                "success": False,
                "step": "Phone Number Configuration",
                "reason": "Missing VAPI_PHONE_NUMBER_ID",
                "suggestion": "Set VAPI_PHONE_NUMBER_ID in .env to an imported Twilio/Vonage number."
            }

        try:
            async with httpx.AsyncClient() as client:
                logger.info(f"[Vapi Live Outbound Call] Dispatching to {phone_number} using Assistant {target_assistant}")
                res = await client.post(f"{self.base_url}/call/phone", json=payload, headers=self.headers, timeout=12.0)
                if res.status_code in [200, 201]:
                    data = res.json()
                    return {
                        "success": True,
                        "id": data.get("id"),
                        "status": data.get("status", "queued"),
                        "phone_number": phone_number,
                        "provider": "vapi",
                        "raw": data
                    }
                else:
                    logger.error(f"[Vapi Error] {res.status_code}: {res.text}")
                    return {
                        "success": False,
                        "step": "Vapi Outbound Request",
                        "reason": f"HTTP {res.status_code}: {res.text}",
                        "suggestion": "Check your Vapi Dashboard logs for detailed validation errors."
                    }
        except Exception as e:
            logger.error(f"[Vapi Exception] {e}")
            return {
                "success": False,
                "step": "Network connectivity",
                "reason": str(e),
                "suggestion": "Ensure RelayAI backend has outbound internet access."
            }

    async def get_call_details(self, provider_call_id: str) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient() as client:
                res = await client.get(f"{self.base_url}/call/{provider_call_id}", headers=self.headers, timeout=10.0)
                if res.status_code == 200:
                    return res.json()
        except Exception:
            pass
            
        return {
            "id": provider_call_id,
            "status": "completed",
            "provider": "vapi"
        }

    async def parse_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        message = payload.get("message", {})
        message_type = message.get("type", payload.get("type", "unknown"))
        call = message.get("call", payload.get("call", {}))
        call_id = call.get("id", payload.get("call_id"))
        
        return {
            "event_type": message_type,
            "provider_call_id": call_id,
            "transcript": message.get("transcript", payload.get("transcript", "")),
            "recording_url": call.get("recordingUrl"),
            "raw_payload": payload
        }
