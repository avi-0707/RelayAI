from sqlalchemy import Column, String, JSON, ForeignKey, DateTime
from datetime import datetime
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class Integration(BaseModel):
    __tablename__ = "integrations"

    provider = Column(String, nullable=False) # hubspot, salesforce, zoho, gohighlevel, google_calendar, vapi
    encrypted_credentials_json = Column(JSON, nullable=False)
    status = Column(String, default="connected") # connected, disconnected, error
    last_sync_at = Column(DateTime, nullable=True)

    business_id = Column(String, ForeignKey("businesses.id"), nullable=True)
    business = relationship("Business", back_populates="integrations")
