from sqlalchemy import Column, String, Float
from app.models.base import BaseModel

class FounderContact(BaseModel):
    __tablename__ = "founder_contacts"

    full_name = Column(String(255), nullable=False)
    company = Column(String(255), nullable=False)
    work_email = Column(String(255), nullable=False)
    website = Column(String(255), nullable=True)
    country = Column(String(100), nullable=True)
    industry = Column(String(100), nullable=True)
    
    monthly_leads = Column(String(100), nullable=True)
    current_crm = Column(String(100), nullable=True)
    current_lead_source = Column(String(100), nullable=True)
    biggest_challenge = Column(String(500), nullable=True)
    estimated_monthly_budget = Column(String(100), nullable=True)
    how_did_you_hear = Column(String(100), nullable=True)
    
    message = Column(String(2000), nullable=False)
    demo_date = Column(String(50), nullable=True)
    demo_time = Column(String(50), nullable=True)
    status = Column(String(50), default="new") # new, contacted, meeting_booked, unqualified
    notes = Column(String(1000), nullable=True)
