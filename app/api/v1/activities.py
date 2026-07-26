from fastapi import APIRouter

router = APIRouter(prefix="/activities", tags=["Activities"])

@router.get("/")
async def get_activities():
    return [
        {
            "id": "act_001",
            "title": "Outbound AI Call Qualified",
            "leadName": "Rahul Sharma",
            "timestamp": "Just now",
            "steps": ["Lead Submitted", "AI Calling", "Qualified", "Appointment Booked"]
        }
    ]
