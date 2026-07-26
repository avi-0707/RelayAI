from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from app.services.call_service import CallService

router = APIRouter(prefix="/simulate", tags=["Simulation"])

class SimulateCallRequest(BaseModel):
    phone_number: Optional[str] = "+91 98765 43210"
    scenario: Optional[str] = "qualified_booking"

@router.post("/")
async def trigger_simulation(req: Optional[SimulateCallRequest] = None):
    phone = req.phone_number if req else "+91 98765 43210"
    scenario = req.scenario if req else "qualified_booking"
    
    call_service = CallService(mode="demo")
    res = await call_service.initiate_outbound_call(
        phone_number=phone,
        lead_id="lead_sim_101",
        scenario=scenario
    )
    return {"status": "success", "simulation": res}
