from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from app.services.call_service import CallService

router = APIRouter(prefix="/calls", tags=["Calls"])

class CallInitiateRequest(BaseModel):
    phone_number: str
    lead_id: Optional[str] = None
    assistant_id: Optional[str] = None
    mode: Optional[str] = "live" # Default to live when initiating calls explicitly

@router.get("/")
async def get_calls():
    return [
        {
            "id": "call_demo_101",
            "phone_number": "+91 98765 43210",
            "duration_seconds": 45,
            "status": "completed",
            "recording_url": "https://storage.relayai.io/recordings/call_demo_101.mp3",
            "transcript_url": "https://storage.relayai.io/transcripts/call_demo_101.txt"
        }
    ]

@router.post("/initiate")
async def initiate_call(req: CallInitiateRequest):
    call_service = CallService(mode=req.mode or "live")
    return await call_service.initiate_outbound_call(
        phone_number=req.phone_number,
        lead_id=req.lead_id,
        assistant_id=req.assistant_id
    )
