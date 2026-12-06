from sqlalchemy import Column, String, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import BaseModel

class Activity(BaseModel):
    __tablename__ = "activities"

    business_id = Column(UUID(as_uuid=True), nullable=True)
    timestamp = Column(String(50), nullable=False)
    title = Column(String(255), nullable=False)
    lead_name = Column(String(255), nullable=False)
    steps = Column(JSON, default=list) # List of step strings
    status = Column(String(50), default="success") # success, in_progress, warning
    industry = Column(String(100), default="real_estate")
