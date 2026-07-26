from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Dict, Any
from pydantic import BaseModel

router = APIRouter(prefix="/leads", tags=["Leads"])

class LeadCreate(BaseModel):
    name: str
    phone: str
    email: str
    company: str
    source: str

@router.get("/")
async def get_leads(limit: int = 50):
    return [
        {
            "id": "lead_demo_001",
            "name": "Rahul Sharma",
            "phone": "+91 98765 43210",
            "company": "TechCorp India",
            "source": "Meta Ads",
            "status": "booked",
            "confidenceScore": 98
        }
    ]

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_lead(payload: LeadCreate):
    return {
        "id": "lead_new_102",
        **payload.model_dump(),
        "status": "qualified",
        "confidenceScore": 95
    }

@router.patch("/{lead_id}")
async def update_lead(lead_id: str, payload: Dict[str, Any]):
    return {
        "id": lead_id,
        "updated": True,
        **payload
    }
