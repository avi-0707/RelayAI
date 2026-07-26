from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.founder_contact import FounderContact

router = APIRouter(prefix="/founder-contact", tags=["Founder Leads"])

class FounderContactCreate(BaseModel):
    full_name: str
    company: str
    work_email: str
    website: Optional[str] = None
    country: Optional[str] = None
    industry: Optional[str] = None
    monthly_leads: Optional[str] = None
    current_crm: Optional[str] = None
    current_lead_source: Optional[str] = None
    biggest_challenge: Optional[str] = None
    estimated_monthly_budget: Optional[str] = None
    how_did_you_hear: Optional[str] = None
    message: str
    demo_date: Optional[str] = None
    demo_time: Optional[str] = None

class FounderContactResponse(FounderContactCreate):
    id: str
    status: str
    created_at: datetime
    notes: Optional[str]

@router.post("/", response_model=dict)
async def create_founder_contact(contact: FounderContactCreate, db: AsyncSession = Depends(get_db)):
    new_contact = FounderContact(
        full_name=contact.full_name,
        company=contact.company,
        work_email=contact.work_email,
        website=contact.website,
        country=contact.country,
        industry=contact.industry,
        monthly_leads=contact.monthly_leads,
        current_crm=contact.current_crm,
        current_lead_source=contact.current_lead_source,
        biggest_challenge=contact.biggest_challenge,
        estimated_monthly_budget=contact.estimated_monthly_budget,
        how_did_you_hear=contact.how_did_you_hear,
        message=contact.message,
        demo_date=contact.demo_date,
        demo_time=contact.demo_time
    )
    db.add(new_contact)
    await db.commit()
    await db.refresh(new_contact)
    return {"status": "success", "id": str(new_contact.id)}

@router.get("/", response_model=List[FounderContactResponse])
async def get_founder_contacts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(FounderContact).order_by(FounderContact.created_at.desc()))
    return result.scalars().all()
