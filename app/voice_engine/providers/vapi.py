import httpx
import uuid
import asyncio
import logging
from typing import Dict, Any, Optional, List
from app.providers.voice.base import VoiceProvider
from app.core.config import settings

logger = logging.getLogger("relayai.voice_engine.vapi_provider")

class VapiVoiceProvider(VoiceProvider):
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.VAPI_API_KEY
        self.base_url = "https://api.vapi.ai"

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def _request_with_retry(self, method: str, endpoint: str, json_data: Optional[Dict[str, Any]] = None, max_retries: int = 3) -> Dict[str, Any]:
        """Resilient HTTP request wrapper with exponential backoff for 429 / 5xx errors."""
        url = f"{self.base_url}{endpoint}"
        backoff = 0.5
        for attempt in range(1, max_retries + 1):
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.request(method, url, json=json_data, headers=self._headers(), timeout=12.0)
                    if response.status_code in [200, 201]:
                        return response.json()
                    elif response.status_code == 429:
                        logger.warning(f"[Vapi Rate Limit 429] Retrying attempt {attempt}/{max_retries} after {backoff}s...")
                        await asyncio.sleep(backoff)
                        backoff *= 2
                    elif response.status_code >= 500:
                        logger.warning(f"[Vapi Server Error {response.status_code}] Attempt {attempt}/{max_retries}...")
                        await asyncio.sleep(backoff)
                        backoff *= 2
                    else:
                        logger.error(f"[Vapi Request Error {response.status_code}] {response.text}")
                        return {"error_code": response.status_code, "message": response.text}
            except Exception as e:
                logger.error(f"[Vapi Network Exception] Attempt {attempt}/{max_retries}: {e}")
                if attempt == max_retries:
                    return {"error": str(e)}
                await asyncio.sleep(backoff)
                backoff *= 2
        return {"error": "Max retries exceeded"}

    async def create_assistant(self, assistant_config: Dict[str, Any]) -> Dict[str, Any]:
        """Create a dynamic Vapi assistant for a business tenant."""
        logger.info(f"[VapiVoiceProvider] Creating dynamic assistant for {assistant_config.get('name', 'Tenant Assistant')}")
        return await self._request_with_retry("POST", "/assistant", json_data=assistant_config)

    async def update_assistant(self, assistant_id: str, assistant_config: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing Vapi assistant configuration."""
        logger.info(f"[VapiVoiceProvider] Updating assistant {assistant_id}")
        return await self._request_with_retry("PATCH", f"/assistant/{assistant_id}", json_data=assistant_config)

    async def delete_assistant(self, assistant_id: str) -> Dict[str, Any]:
        """Delete a Vapi assistant."""
        logger.info(f"[VapiVoiceProvider] Deleting assistant {assistant_id}")
        return await self._request_with_retry("DELETE", f"/assistant/{assistant_id}")

    async def make_outbound_call(self, phone_number: str, assistant_id: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Dispatch an outbound phone call using Vapi API."""
        if not self.api_key:
            call_id = f"vapi_sim_{uuid.uuid4().hex[:12]}"
            return {
                "id": call_id,
                "status": "queued",
                "phone_number": phone_number,
                "provider": "vapi",
                "simulated": True
            }

        payload: Dict[str, Any] = {
            "customer": {"number": phone_number},
            "metadata": metadata or {}
        }

        if settings.VAPI_PHONE_NUMBER_ID:
            payload["phoneNumberId"] = settings.VAPI_PHONE_NUMBER_ID

        if assistant_id and not assistant_id.startswith("biz_"):
            payload["assistantId"] = assistant_id
        else:
            session_cfg = (metadata or {}).get("session_config", {})
            payload["assistant"] = {
                "firstMessage": session_cfg.get("initial_greeting", "Hello! This is Maya from RelayAI. How can I help you today?"),
                "model": {
                    "provider": session_cfg.get("llm_provider", "openai"),
                    "model": session_cfg.get("llm_model", "gpt-4o-mini"),
                    "temperature": session_cfg.get("temperature", 0.7),
                    "messages": [
                        {"role": "system", "content": session_cfg.get("system_prompt", "You are Maya, an AI voice receptionist for RelayAI.")}
                    ]
                },
                "voice": {
                    "provider": "11labs",
                    "voiceId": "21m00Tcm4TlvDq8ikWAM"
                }
            }

        logger.info(f"[VapiVoiceProvider] Dispatching outbound phone call to {phone_number}")
        res = await self._request_with_retry("POST", "/call/phone", json_data=payload)
        
        if "id" not in res and "error" in res:
            res["id"] = f"vapi_err_{uuid.uuid4().hex[:8]}"
            res["status"] = "failed"
            res["provider"] = "vapi"

        return res

    async def end_call(self, call_id: str) -> Dict[str, Any]:
        """End an active Vapi call."""
        logger.info(f"[VapiVoiceProvider] Ending call {call_id}")
        return await self._request_with_retry("POST", f"/call/{call_id}/stop")

    async def get_call_details(self, provider_call_id: str) -> Dict[str, Any]:
        """Fetch details & transcript for a Vapi call."""
        return await self._request_with_retry("GET", f"/call/{provider_call_id}")

    async def list_calls(self, limit: int = 20) -> List[Dict[str, Any]]:
        """List recent Vapi calls."""
        res = await self._request_with_retry("GET", f"/call?limit={limit}")
        return res if isinstance(res, list) else []

    async def parse_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Parse raw Vapi webhook into standardized RelayAI event format."""
        message = payload.get("message", {})
        message_type = message.get("type", payload.get("type", "unknown"))
        call = message.get("call", payload.get("call", {}))
        call_id = call.get("id", payload.get("call_id", f"call_{uuid.uuid4().hex[:8]}"))

        return {
            "event_type": message_type,
            "provider_call_id": call_id,
            "transcript": message.get("transcript", payload.get("transcript", "")),
            "recording_url": call.get("recordingUrl"),
            "raw_payload": payload
        }
