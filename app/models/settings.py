from sqlalchemy import Column, String, Integer, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import BaseModel

class Settings(BaseModel):
    __tablename__ = "settings"

    business_id = Column(UUID(as_uuid=True), nullable=True)
    voice_model = Column(String(100), default="ElevenLabs Neural v3 (Maya)")
    call_delay_seconds = Column(Integer, default=4)
    retry_attempts = Column(Integer, default=3)
    crm_connected = Column(Boolean, default=True)
    google_calendar_connected = Column(Boolean, default=True)
    whatsapp_notifications = Column(Boolean, default=True)
