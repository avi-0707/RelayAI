from sqlalchemy import Column, Integer, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import BaseModel

class Analytics(BaseModel):
    __tablename__ = "analytics"

    business_id = Column(UUID(as_uuid=True), nullable=True)
    todays_leads = Column(Integer, default=124)
    qualified_leads = Column(Integer, default=93)
    active_calls = Column(Integer, default=3)
    appointments_today = Column(Integer, default=17)
    avg_response_time_sec = Column(Float, default=4.2)
    conversion_rate_percent = Column(Float, default=75.0)
    revenue_pipeline_val = Column(Float, default=1425000)
