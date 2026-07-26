import json
import logging
from fastapi import APIRouter, Request, Header, HTTPException
from typing import Dict, Any, Optional
from app.voice_engine.providers.vapi import VapiVoiceProvider
from app.voice_engine.events.parser import VapiEventParser
from app.services.call_service import CallService
from app.services.rag_service import rag_service
from app.services.calendar_service import calendar_service
from app.events.bus import event_bus

logger = logging.getLogger("relayai.webhooks.vapi")
router = APIRouter(prefix="/webhooks", tags=["Webhooks"])
vapi_provider = VapiVoiceProvider()
call_service = CallService(voice_provider=vapi_provider)

@router.post("/vapi")
async def handle_vapi_webhook(request: Request, x_vapi_secret: Optional[str] = Header(None)):
    """Primary Vapi webhook handler for real-time call events & mid-call tool calls."""
    try:
        payload: Dict[str, Any] = await request.json()
        message = payload.get("message", {})
        message_type = message.get("type", payload.get("type", "unknown"))
        call_id = message.get("call", {}).get("id", payload.get("call_id", "call_vapi_101"))
        tenant_id = message.get("call", {}).get("metadata", {}).get("tenant_id", "biz_demo_101")

        logger.info(f"[Vapi Webhook] Received {message_type} for call {call_id}")

        # Standardize & Publish normalized event to EventBus
        event_data = VapiEventParser.parse_event(payload)
        await event_bus.publish(event_data.get("type", "VAPI_EVENT"), event_data)

        # 1. Mid-call Vapi Tool / Function Execution
        if message_type in ["tool-calls", "function-call"]:
            tool_calls = message.get("toolCalls", [])
            if not tool_calls and "functionCall" in message:
                tool_calls = [message["functionCall"]]

            results = []
            for tc in tool_calls:
                func_name = tc.get("function", {}).get("name") or tc.get("name")
                args = tc.get("function", {}).get("arguments") or tc.get("arguments", {})
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except Exception:
                        args = {}

                tool_result_str = "Execution complete"

                if func_name in ["search_knowledge_base", "query_knowledge", "rag_search"]:
                    query_str = args.get("query", "pricing and availability")
                    kb_results = await rag_service.query_knowledge(query=query_str, top_k=2, business_id=tenant_id)
                    tool_result_str = "\n".join([f"- [{r['source_filename']}]: {r['text_content']}" for r in kb_results]) or "No matching documentation found."

                elif func_name == "check_calendar":
                    date = args.get("date", "2026-07-25")
                    slot = args.get("time_slot", "15:00")
                    avail = calendar_service.is_slot_available(date, slot, tenant_id)
                    tool_result_str = f"Slot {date} {slot} availability: {'Available' if avail else 'Booked'}"

                elif func_name == "book_appointment":
                    date = args.get("date", "2026-07-25")
                    slot = args.get("time_slot", "15:00")
                    name = args.get("lead_name", "Valued Lead")
                    phone = args.get("lead_phone", "+91 98765 43210")
                    res = calendar_service.book_slot_sync(date, slot, name, phone, tenant_id)
                    tool_result_str = f"Appointment booking result: {res.get('status')}"

                elif func_name in ["lookup_customer", "crm_lookup"]:
                    phone = args.get("phone", "+91 98765 43210")
                    tool_result_str = f"Customer lookup for {phone}: Verified Premium VIP."

                elif func_name == "transfer_call":
                    dest = args.get("destination", "+18005550199")
                    tool_result_str = f"Initiating call transfer to {dest}"

                results.append({
                    "toolCallId": tc.get("id"),
                    "result": tool_result_str
                })

            return {"results": results}

        # 2. Call Completion Report
        if message_type in ["call.completed", "end-of-call-report"]:
            transcript = message.get("transcript", payload.get("transcript", ""))
            duration = message.get("duration", 45)
            await call_service.process_call_completion(
                call_id=call_id,
                lead_id="lead_demo_001",
                transcript=transcript,
                duration=int(duration)
            )

        return {"status": "success", "event_processed": message_type}
    except Exception as e:
        logger.error(f"[Vapi Webhook Exception] {e}")
        raise HTTPException(status_code=400, detail=str(e))
