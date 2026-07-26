from sqlalchemy import Column, String, Float, JSON
from app.models.base import BaseModel

class PricingConfiguration(BaseModel):
    __tablename__ = "pricing_configurations"

    country = Column(String(50), default="global")
    telephony_cost = Column(Float, default=0.014)
    ai_cost = Column(Float, default=0.005)
    transcription_cost = Column(Float, default=0.004)
    hosting_cost = Column(Float, default=0.01)
    storage_cost = Column(Float, default=0.002)
    profit_margin = Column(Float, default=55.0)
    currency = Column(String(10), default="USD")
    
    # JSON field for providers breakdown if needed
    providers_config = Column(JSON, nullable=True)
