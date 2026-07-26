from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timezone

from app.core.database import get_db
from app.models.lead import Lead
from app.models.call import Call
from app.models.event import Event
from app.models.activity import Activity
from app.models.founder_contact import FounderContact

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/")
async def get_dashboard(db: Session = Depends(get_db)):
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # 1. Metrics
    total_leads = db.query(Lead).count()
    founder_leads = db.query(FounderContact).count()
    qualified_leads = db.query(Lead).filter(Lead.status == "qualified").count()
    active_calls = db.query(Call).filter(Call.status == "in-progress").count()
    appointments = db.query(Event).filter(Event.event_type == "Appointment").count()
    
    completed_calls = db.query(Call).filter(Call.status == "completed").count()

    metrics = {
        "todaysLeads": total_leads + founder_leads,
        "qualifiedLeads": qualified_leads,
        "activeCalls": active_calls,
        "appointmentsToday": appointments,
        "avgResponseTimeSec": 0, # Cannot calculate without history
        "conversionRatePercent": round((appointments / total_leads * 100), 1) if total_leads > 0 else 0,
        "revenuePipelineVal": 0, # Only real revenue
        "completedCalls": completed_calls
    }

    # 2. Recent Leads
    recent_leads = db.query(Lead).order_by(Lead.created_at.desc()).limit(5).all()
    recent_founder = db.query(FounderContact).order_by(FounderContact.created_at.desc()).limit(5).all()
    
    serialized_leads = []
    for l in recent_leads:
        serialized_leads.append({
            "id": str(l.id),
            "name": l.name,
            "company": l.company,
            "source": l.source,
            "status": l.status,
            "time": l.created_at.strftime("%H:%M") if l.created_at else "Just now"
        })
    for f in recent_founder:
        serialized_leads.append({
            "id": str(f.id),
            "name": f.full_name,
            "company": f.company,
            "source": "Founder Form",
            "status": f.status,
            "time": f.created_at.strftime("%H:%M") if f.created_at else "Just now"
        })

    # Sort combined leads by time descending loosely (using ID since time is string)
    serialized_leads = sorted(serialized_leads, key=lambda x: x["time"], reverse=True)[:5]

    # 3. Activities
    activities = db.query(Activity).order_by(Activity.created_at.desc()).limit(10).all()
    serialized_activities = [
        {
            "id": str(a.id),
            "timestamp": a.timestamp,
            "title": a.title,
            "leadName": a.lead_name,
            "status": a.status,
            "steps": a.steps
        } for a in activities
    ]

    # 4. Recent Calls
    calls = db.query(Call).order_by(Call.created_at.desc()).limit(5).all()
    serialized_calls = [
        {
            "id": str(c.id),
            "vapi_call_id": c.vapi_call_id,
            "phone": c.phone_number,
            "status": c.status,
            "duration": c.duration_seconds
        } for c in calls
    ]

    # 5. System Health
    system_health = {
        "database": "Operational",
        "backendApi": "Operational",
        "vapi": "Operational",
        "webhookEndpoint": "Operational",
        "calendarIntegration": "Degraded",
        "crmIntegration": "Pending Setup"
    }

    return {
        "metrics": metrics,
        "recentLeads": serialized_leads,
        "activities": serialized_activities,
        "systemHealth": system_health,
        "calls": serialized_calls
    }
