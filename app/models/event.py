from sqlalchemy import Column, String, Boolean, ForeignKey, Float
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import BaseModel

class Event(BaseModel):
    __tablename__ = "events"

    event_type = Column(String(50), nullable=False) # Appointment, Meeting, Reminder, Follow-up, Call, Task
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id"), nullable=True)
    calendar_event_id = Column(String(100), nullable=True)
    
    title = Column(String(255), nullable=False)
    date = Column(String(50), nullable=False)
    time = Column(String(50), nullable=False)
    status = Column(String(50), default="pending") # confirmed, pending, completed, cancelled
    
    meeting_link = Column(String(500), nullable=True)
    agent_name = Column(String(100), nullable=True)
    notes = Column(String(1000), nullable=True)
    reminder_sent = Column(Boolean, default=False)
    
    # Optional metadata
    lead_name = Column(String(255), nullable=True)
    lead_email = Column(String(255), nullable=True)
