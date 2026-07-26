from sqlalchemy import Column, String, JSON, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class Agent(BaseModel):
    __tablename__ = "agents"

    name = Column(String, nullable=False)
    industry = Column(String, nullable=False, default="real_estate")
    vapi_assistant_id = Column(String, nullable=True)
    voice_id = Column(String, default="Maya-Neural-v3")
    language = Column(String, default="en-US")
    greeting = Column(String, nullable=True)
    system_prompt = Column(String, nullable=True)
    
    qualification_questions_json = Column(JSON, nullable=True)
    business_rules_json = Column(JSON, nullable=True)
    transfer_phone_number = Column(String, nullable=True)
    
    calendar_enabled = Column(Boolean, default=True)
    crm_enabled = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)

    business_id = Column(String, ForeignKey("businesses.id"), nullable=True)
    business = relationship("Business", back_populates="agents")
