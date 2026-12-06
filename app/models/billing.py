from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from app.models.base import BaseModel

class Subscription(BaseModel):
    __tablename__ = "subscriptions"

    business_id = Column(String, ForeignKey("businesses.id"), nullable=False, unique=True, index=True)
    stripe_customer_id = Column(String, nullable=True)
    stripe_subscription_id = Column(String, nullable=True)
    plan_type = Column(String, nullable=False, default="starter") # starter | pro | enterprise
    status = Column(String, nullable=False, default="active") # active | past_due | canceled
    current_period_end = Column(DateTime, nullable=True)

class UsageRecord(BaseModel):
    __tablename__ = "usage_records"

    business_id = Column(String, ForeignKey("businesses.id"), nullable=False, index=True)
    call_seconds = Column(Integer, nullable=False, default=0)
    tokens_used = Column(Integer, nullable=False, default=0)
