from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Any
from datetime import datetime

class LeadCreate(BaseModel):
    name: str
    phone: str
    email: str
    company: Optional[str] = None
    source: Optional[str] = "Meta Ads"
    industry: Optional[str] = "real_estate"

class LeadUpdate(BaseModel):
    status: Optional[str] = None
    internal_notes: Optional[str] = None
    confidence_score: Optional[int] = None

class LeadOut(BaseModel):
    id: str
    name: str
    phone: str
    email: str
    company: Optional[str] = None
    avatar: Optional[str] = None
    source: str
    status: str
    confidence_score: int
    industry: str
    qualification_answers: List[Any] = []
    internal_notes: Optional[str] = None
    intelligence_summary: Optional[Any] = None
    conversation: List[Any] = []
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
