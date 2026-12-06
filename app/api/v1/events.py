from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from pydantic import BaseModel
from typing import List, Optional
from app.core.database import get_db
from app.models.event import Event

router = APIRouter(prefix="/events", tags=["Calendar Events"])

class EventCreate(BaseModel):
    event_type: str
    title: str
    date: str
    time: str
    status: Optional[str] = "pending"
    lead_name: Optional[str] = None
    lead_email: Optional[str] = None
    meeting_link: Optional[str] = None
    notes: Optional[str] = None

class EventResponse(EventCreate):
    id: str

@router.get("/", response_model=List[EventResponse])
async def get_events(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Event).order_by(Event.date, Event.time))
    return result.scalars().all()

@router.post("/", response_model=dict)
async def create_event(event: EventCreate, db: AsyncSession = Depends(get_db)):
    new_event = Event(
        event_type=event.event_type,
        title=event.title,
        date=event.date,
        time=event.time,
        status=event.status,
        lead_name=event.lead_name,
        lead_email=event.lead_email,
        meeting_link=event.meeting_link,
        notes=event.notes
    )
    db.add(new_event)
    await db.commit()
    await db.refresh(new_event)
    return {"status": "success", "id": str(new_event.id)}
