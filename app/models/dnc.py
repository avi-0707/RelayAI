from sqlalchemy import Column, String, ForeignKey
from app.models.base import BaseModel

class DNCRecord(BaseModel):
    __tablename__ = "dnc_records"

    phone_number = Column(String, nullable=False, index=True)
    reason = Column(String, nullable=True, default="Requested by contact")
    business_id = Column(String, ForeignKey("businesses.id"), nullable=False)
