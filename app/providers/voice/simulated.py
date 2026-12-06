import asyncio
import uuid
from typing import Dict, Any, Optional, List
from app.providers.voice.base import VoiceProvider
from app.events.bus import event_bus
from app.events.events import EventTypes

class ScenarioPresets:
    QUALIFIED_BOOKING = "qualified_booking"
    PRICE_OBJECTION = "price_objection"
    NO_SHOW_FOLLOWUP = "no_show_followup"

SCENARIOS: Dict[str, List[Dict[str, Any]]] = {
    ScenarioPresets.QUALIFIED_BOOKING: [
        {"turn": 1, "sender": "ai", "text": "Hello Rahul! This is Maya from Apex Luxury Properties. I noticed you requested info about our 3BHK luxury suites.", "delay": 1.2, "state": "speaking"},
        {"turn": 2, "sender": "lead", "text": "Hi Maya, yes! I'm looking for a 3BHK near Whitefield with good amenities.", "delay": 2.0, "state": "listening"},
        {"turn": 3, "sender": "ai", "text": "Wonderful! We have 2 premium corner units with private balconies starting at ₹1.45Cr. Would you like to schedule a private tour tomorrow?", "delay": 2.5, "state": "thinking"},
        {"turn": 4, "sender": "lead", "text": "Tomorrow at 10 AM works great for me.", "delay": 1.8, "state": "listening"},
        {"turn": 5, "sender": "ai", "text": "Perfect! I have reserved 10:00 AM for you and synced your Google Calendar. Confirmation sent!", "delay": 2.2, "state": "speaking"}
    ],
    ScenarioPresets.PRICE_OBJECTION: [
        {"turn": 1, "sender": "ai", "text": "Hello Rahul! Thanks for reaching out to Apex Luxury Properties.", "delay": 1.2, "state": "speaking"},
        {"turn": 2, "sender": "lead", "text": "Hi, ₹1.45Cr seems a bit above my budget. Do you have anything under ₹1.1Cr?", "delay": 2.2, "state": "listening"},
        {"turn": 3, "sender": "ai", "text": "I completely understand! We have flexible payment plans and 2BHK luxury options starting at ₹95L. Let me send the digital brochure to your WhatsApp.", "delay": 2.8, "state": "thinking"}
    ]
}

class SimulatedVoiceProvider(VoiceProvider):
    def __init__(self, default_scenario: str = ScenarioPresets.QUALIFIED_BOOKING):
        self.default_scenario = default_scenario

    async def make_outbound_call(self, phone_number: str, assistant_id: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        call_id = f"sim_call_{uuid.uuid4().hex[:10]}"
        scenario_key = (metadata or {}).get("scenario", self.default_scenario)
        scenario = SCENARIOS.get(scenario_key, SCENARIOS[ScenarioPresets.QUALIFIED_BOOKING])

        # Async background execution simulating real-time call progression & WebSocket delta streams
        asyncio.create_task(self._run_simulated_call_flow(call_id, phone_number, scenario, metadata))

        return {
            "id": call_id,
            "status": "in_progress",
            "phone_number": phone_number,
            "provider": "simulated",
            "scenario": scenario_key
        }

    async def _run_simulated_call_flow(self, call_id: str, phone_number: str, script: List[Dict[str, Any]], metadata: Optional[Dict[str, Any]]):
        # 1. Publish Call Started Event
        await event_bus.publish(EventTypes.TRANSCRIPT_UPDATED, {
            "call_id": call_id,
            "status": "in_progress",
            "speech_state": "speaking",
            "text": "Call Initiated...",
            "phone_number": phone_number,
            "metadata": metadata
        })

        # 2. Iterate through scenario script emitting transcript deltas
        for turn in script:
            await asyncio.sleep(turn["delay"])
            await event_bus.publish(EventTypes.TRANSCRIPT_UPDATED, {
                "call_id": call_id,
                "status": "in_progress",
                "speech_state": turn["state"],
                "turn_id": turn["turn"],
                "sender": turn["sender"],
                "text": turn["text"],
                "phone_number": phone_number
            })

        # 3. Finalize Call Completed Event with Analysis Payload
        await asyncio.sleep(1.5)
        await event_bus.publish(EventTypes.CALL_COMPLETED, {
            "call_id": call_id,
            "lead_id": (metadata or {}).get("lead_id", "lead_sim_101"),
            "phone_number": phone_number,
            "duration": 38,
            "transcript": " ".join([t["text"] for t in script]),
            "recording_url": f"https://storage.relayai.io/simulated/{call_id}.mp3",
            "transcript_url": f"https://storage.relayai.io/simulated/{call_id}.txt",
            "analysis": {
                "intent": "Property Booking & Pricing Query",
                "sentiment": "positive",
                "confidence": 0.98,
                "lead_score": 95,
                "summary": "Qualified inbound lead for 3BHK luxury corner unit. Appointment scheduled.",
                "next_action": "Calendar Synced & WhatsApp Brochure Dispatched",
                "urgency": "high",
                "follow_up_required": True
            }
        })

    async def get_call_details(self, provider_call_id: str) -> Dict[str, Any]:
        return {
            "id": provider_call_id,
            "duration": 38,
            "status": "completed",
            "recording_url": f"https://storage.relayai.io/simulated/{provider_call_id}.mp3",
            "transcript_url": f"https://storage.relayai.io/simulated/{provider_call_id}.txt"
        }

    async def parse_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "event_type": payload.get("event", "call.completed"),
            "provider_call_id": payload.get("call_id", "sim_123"),
            "transcript": payload.get("transcript", ""),
            "raw_payload": payload
        }
