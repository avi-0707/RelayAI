from sqlalchemy import Column, String, Integer, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import BaseModel

class Lead(BaseModel):
    __tablename__ = "leads"

    business_id = Column(UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=True)
    name = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=False)
    email = Column(String(255), nullable=False)
    company = Column(String(255), nullable=True)
    avatar = Column(String(500), nullable=True)
    source = Column(String(100), default="Meta Ads")
    status = Column(String(50), default="queued") # booked, qualified, in_progress, unqualified, queued
    confidence_score = Column(Integer, default=95)
    industry = Column(String(100), default="real_estate")
    
    qualification_answers = Column(JSON, default=list) # List of QA dicts
    internal_notes = Column(String(1000), nullable=True)
    intelligence_summary = Column(JSON, nullable=True) # Full intelligence payload
    conversation = Column(JSON, default=list) # Transcript turns list
