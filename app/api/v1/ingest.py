import logging
from fastapi import APIRouter, Request, HTTPException, Header
from typing import Dict, Any, Optional
import uuid

logger = logging.getLogger("relayai.ingest")
router = APIRouter(prefix="/webhooks/ingest", tags=["Lead Ingestion"])

@router.post("/{tenant_token}")
async def generic_webhook_ingest(tenant_token: str, request: Request, authorization: Optional[str] = Header(None)):
    """
    Universal Lead Ingestion Webhook.
    Receives payloads from HubSpot, Facebook, Zapier, etc.
    """
    try:
        payload = await request.json()
        logger.info(f"[Lead Engine] Received generic webhook payload for tenant {tenant_token}")
        
        # Determine the source (Hubspot, FB, Generic)
        source = "Webhook"
        if "hubspot" in str(request.headers).lower():
            source = "HubSpot"
        elif "facebook" in str(request.headers).lower():
            source = "Facebook Lead Ads"
            
        # Basic normalization heuristic
        normalized = {
            "source": source,
            "raw": payload
        }
        
        # Attempt to map standard fields
        for key, value in payload.items():
            k = str(key).lower()
            if "email" in k: normalized["email"] = value
            elif "phone" in k or "tel" in k or "mobile" in k: normalized["phone"] = value
            elif "name" in k or "first" in k: normalized["name"] = value
            
        return {
            "status": "success",
            "message": "Lead ingested successfully",
            "normalized": normalized
        }
        
    except Exception as e:
        logger.error(f"[Lead Engine Exception] {e}")
        raise HTTPException(status_code=400, detail="Invalid payload")
