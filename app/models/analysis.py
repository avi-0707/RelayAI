import uuid
from sqlalchemy import Column, String, Integer, Float, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class ConversationAnalysis(BaseModel):
    __tablename__ = "conversation_analyses"

    call_id = Column(String, ForeignKey("calls.id"), nullable=False, unique=True)
    intent = Column(String, nullable=True)
    sentiment = Column(String, nullable=True) # positive, neutral, negative
    confidence = Column(Float, default=0.95)
    lead_score = Column(Integer, default=50)
    summary = Column(String, nullable=True)
    next_action = Column(String, nullable=True)
    entities_json = Column(JSON, nullable=True) # Extracted names, dates, specs
    objections_json = Column(JSON, nullable=True) # Price, timing, competition
    budget = Column(String, nullable=True)
    urgency = Column(String, nullable=True) # high, medium, low
    follow_up_required = Column(Boolean, default=False)

    call = relationship("Call", back_populates="analysis")
