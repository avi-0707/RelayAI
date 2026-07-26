import uuid
from typing import Dict, Any, Optional
from app.providers.voice.base import VoiceProvider
from app.providers.factory import ProviderFactory
from app.core.tenant import get_current_tenant_id
from app.events.bus import event_bus
from app.events.events import EventTypes
from app.services.billing_service import billing_service

class CallService:
    def __init__(self, mode: str = "live", api_key: Optional[str] = None, voice_provider: Optional[VoiceProvider] = None):
        self.mode = mode
        self.voice_provider = voice_provider or ProviderFactory.get_voice_provider(mode=mode, api_key=api_key)

    async def initiate_outbound_call(self, phone_number: str, lead_id: Optional[str] = None, assistant_id: Optional[str] = None, scenario: str = "qualified_booking") -> Dict[str, Any]:
        tenant_id = get_current_tenant_id()

        # 1. Quota Check (Live tenants only - Demo tenants bypass)
        allowed, remaining_sec, limit_min = billing_service.check_quota_allowed(tenant_id, mode=self.mode)
        if not allowed:
            return {
                "success": False,
                "step": "Billing",
                "reason": f"Monthly call minute quota ({limit_min} mins) exceeded.",
                "suggestion": "Please upgrade your plan in Settings."
            }

        # 2. Vapi Outbound Call
        call_res = await self.voice_provider.make_outbound_call(
            phone_number=phone_number,
            assistant_id=assistant_id,
            metadata={
                "lead_id": lead_id,
                "tenant_id": tenant_id,
                "scenario": scenario
            }
        )
        
        if not call_res.get("success", True):
            return call_res # Pass the structured diagnostic error upwards
            
        call_id = call_res.get("id", f"call_{uuid.uuid4().hex[:10]}")

        await event_bus.publish(EventTypes.TRANSCRIPT_UPDATED, {
            "event_type": EventTypes.TRANSCRIPT_UPDATED,
            "tenant_id": tenant_id,
            "call_id": call_id,
            "status": "in_progress",
            "speech_state": "speaking",
            "text": "Initiating Vapi outbound voice call...",
            "phone_number": phone_number,
            "lead_id": lead_id
        })

        return {
            "success": True,
            "call_id": call_id,
            "status": call_res.get("status", "in_progress"),
            "phone_number": phone_number,
            "mode": self.mode,
            "provider_response": call_res
        }

    async def process_call_completion(self, call_id: str, lead_id: str, transcript: str, duration: int) -> Dict[str, Any]:
        tenant_id = get_current_tenant_id()
        new_total_sec = billing_service.record_call_usage(tenant_id, duration, mode=self.mode)

        analysis_data = {
            "intent": "Property Booking & Pricing Query",
            "sentiment": "positive",
            "confidence": 0.98,
            "lead_score": 95,
            "summary": "Qualified lead for luxury 3BHK unit. Appointment scheduled.",
            "next_action": "Google Calendar Synced",
            "urgency": "high",
            "follow_up_required": True,
            "flagged_moments": []
        }

        await event_bus.publish(EventTypes.CALL_COMPLETED, {
            "event_type": EventTypes.CALL_COMPLETED,
            "tenant_id": tenant_id,
            "call_id": call_id,
            "lead_id": lead_id,
            "duration": duration,
            "transcript": transcript,
            "analysis": analysis_data,
            "usage_seconds": new_total_sec
        })

        return {
            "call_id": call_id,
            "status": "completed",
            "mode": self.mode,
            "analysis": analysis_data
        }
