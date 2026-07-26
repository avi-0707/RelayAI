from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from app.services.agent_service import AgentService
from app.providers.voice.vapi import VapiProvider
from app.core.config import settings

router = APIRouter(prefix="/agents", tags=["AI Agent Builder"])

class CreateAgentRequest(BaseModel):
    name: str
    industry: str
    prompt: str
    voice_id: Optional[str] = "Maya-Neural-v3"
    transfer_phone_number: Optional[str] = None

class SyncAgentRequest(BaseModel):
    assistant_id: Optional[str] = None
    prompt: str
    voice_id: str

@router.get("/")
async def list_agents():
    return [
        {
            "id": "agent_01",
            "name": "Maya (Inbound Receptionist)",
            "industry": "real_estate",
            "voice_id": "Maya-Neural-v3",
            "greeting": "Hello! Thank you for calling Apex Luxury Properties. How can I assist you today?",
            "is_active": True
        }
    ]

@router.post("/")
async def create_agent(req: CreateAgentRequest):
    agent_config = AgentService.create_agent_config(
        business_id="biz_demo_101",
        name=req.name,
        industry=req.industry,
        prompt=req.prompt,
        voice_id=req.voice_id or "Maya-Neural-v3"
    )
    return agent_config

@router.patch("/sync-vapi")
async def sync_agent_to_vapi(req: SyncAgentRequest):
    provider = VapiProvider()
    target = req.assistant_id or settings.VAPI_ASSISTANT_ID
    if not target:
        return {"success": False, "step": "Config", "reason": "No VAPI_ASSISTANT_ID provided", "suggestion": "Ensure an assistant ID is passed or stored in .env"}
        
    return await provider.sync_assistant(
        assistant_id=target,
        prompt=req.prompt,
        voice_id=req.voice_id
    )
