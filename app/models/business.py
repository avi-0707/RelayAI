from sqlalchemy import Column, String, JSON
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class Business(BaseModel):
    __tablename__ = "businesses"

    name = Column(String, nullable=False)
    mode = Column(String, nullable=False, default="demo") # "demo" | "live"
    industry = Column(String, nullable=False, default="real_estate")
    phone_number = Column(String, nullable=True)
    timezone = Column(String, default="Asia/Kolkata")
    settings_json = Column(JSON, nullable=True)

    users = relationship("User", back_populates="business", cascade="all, delete-orphan")
    leads = relationship("Lead", back_populates="business", cascade="all, delete-orphan")
    agents = relationship("Agent", back_populates="business", cascade="all, delete-orphan")
    integrations = relationship("Integration", back_populates="business", cascade="all, delete-orphan")
