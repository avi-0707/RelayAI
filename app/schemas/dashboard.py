from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Any
from app.schemas.lead import LeadOut

class MetricsOut(BaseModel):
    todays_leads: int
    qualified_leads: int
    active_calls: int
    appointments_today: int
    avg_response_time_sec: float
    conversion_rate_percent: float
    revenue_pipeline_val: float

class BrainStateOut(BaseModel):
    current_call_lead: str
    thinking_text: str
    confidence: int
    detected_intent: str
    recommended_action: str
    speech_state: str
    lead_score: int
    objections_detected: List[str]
    recommended_followup: str

class DashboardDataOut(BaseModel):
    metrics: MetricsOut
    brain_state: BrainStateOut
    recent_leads: List[LeadOut]
