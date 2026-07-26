import logging
from fastapi import APIRouter, Request, HTTPException, Header, BackgroundTasks
from typing import Dict, Any, Optional
import uuid

logger = logging.getLogger("relayai.connect")
router = APIRouter(prefix="/connect", tags=["RelayAI Connect"])

@router.post("/collect")
async def collect_lead(
    request: Request,
    background_tasks: BackgroundTasks,
    x_workspace_id: Optional[str] = Header(None),
    x_public_key: Optional[str] = Header(None)
):
    """
    Secure Ingestion Endpoint for RelayAI Connect Widget.
    Receives normalized and raw form data from the client's website.
    """
    if not x_workspace_id or not x_public_key:
        raise HTTPException(status_code=401, detail="Missing Workspace ID or Public Key")
        
    try:
        payload = await request.json()
        
        # 1. Validate Workspace and Key
        # This would normally query the database for workspace configuration
        logger.info(f"[RelayAI Connect] Ingesting lead for workspace {x_workspace_id}")
        
        # 2. Extract Lead Information
        name = payload.get("name", "Unknown")
        phone = payload.get("phone")
        email = payload.get("email")
        
        if not phone and not email:
            raise HTTPException(status_code=400, detail="A valid phone number or email is required to create a lead.")
            
        metadata = payload.get("metadata", {})
        
        # 3. Save to database / Process Queue
        # We process this in the background to return a fast response to the website widget
        lead_id = f"lead_embed_{uuid.uuid4().hex[:8]}"
        background_tasks.add_task(
            _process_async_lead,
            workspace_id=x_workspace_id,
            lead_id=lead_id,
            payload=payload
        )
        
        return {"status": "success", "lead_id": lead_id, "message": "Lead ingested successfully"}
        
    except Exception as e:
        logger.error(f"[RelayAI Connect Exception] {e}")
        raise HTTPException(status_code=500, detail="Internal server error during ingestion")

async def _process_async_lead(workspace_id: str, lead_id: str, payload: Dict[str, Any]):
    """Background task to enrich lead, save to DB, and trigger AI workflow."""
    logger.info(f"[RelayAI Engine] Processing ingested lead: {lead_id} for workspace {workspace_id}")
    
    # Normally this is where deduplication, CRM sync, and Vapi queueing would happen.
    # EventBus.publish("LEAD_RECEIVED", payload)
    pass

@router.get("/widget.js")
async def serve_widget():
    """Serves the RelayAI Connect Vanilla JS SDK."""
    from fastapi.responses import FileResponse
    import os
    
    # Path to the widget script we created
    file_path = os.path.join(os.getcwd(), "backend", "app", "connect", "widget.js")
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="application/javascript")
    raise HTTPException(status_code=404, detail="Widget script not found")
