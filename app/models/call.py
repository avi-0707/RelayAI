from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class Call(BaseModel):
    __tablename__ = "calls"

    vapi_call_id = Column(String, unique=True, index=True, nullable=True)
    phone_number = Column(String, nullable=False)
    duration_seconds = Column(Integer, default=0)
    recording_url = Column(String, nullable=True) # Object storage S3/GCS URL
    transcript_url = Column(String, nullable=True) # Object storage transcript log URL
    status = Column(String, default="completed") # queued, in-progress, completed, failed
    outcome = Column(String, nullable=True) # qualified, booked, missed, voicemail

    lead_id = Column(String, ForeignKey("leads.id"), nullable=True)
    business_id = Column(String, ForeignKey("businesses.id"), nullable=True)

    lead = relationship("Lead", back_populates="calls")
    analysis = relationship("ConversationAnalysis", back_populates="call", uselist=False, cascade="all, delete-orphan")
