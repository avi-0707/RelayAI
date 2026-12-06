import logging
from typing import Dict, Any
from app.events.bus import event_bus
from app.events.events import EventTypes
from app.websocket.manager import ws_manager

logger = logging.getLogger(__name__)

async def analytics_consumer(payload: Dict[str, Any]):
    logger.info(f"[AnalyticsConsumer] Calculating metrics for call {payload.get('call_id')}")

async def notifications_consumer(payload: Dict[str, Any]):
    logger.info(f"[NotificationsConsumer] Generating in-app notification")

async def crm_sync_consumer(payload: Dict[str, Any]):
    logger.info(f"[CRMSyncConsumer] Dispatching CRM background sync task")

async def dashboard_websocket_consumer(payload: Dict[str, Any]):
    tenant_id = payload.get("tenant_id", "biz_demo_101")
    event_type = payload.get("event_type", EventTypes.TRANSCRIPT_UPDATED)
    logger.info(f"[WebSocketConsumer] Broadcasting '{event_type}' to tenant '{tenant_id}'")
    
    await ws_manager.broadcast_to_tenant(
        tenant_id=tenant_id,
        event_type=event_type,
        data=payload
    )

def register_consumers():
    event_bus.subscribe(EventTypes.CALL_COMPLETED, analytics_consumer)
    event_bus.subscribe(EventTypes.CALL_COMPLETED, notifications_consumer)
    event_bus.subscribe(EventTypes.CALL_COMPLETED, crm_sync_consumer)
    event_bus.subscribe(EventTypes.CALL_COMPLETED, dashboard_websocket_consumer)
    event_bus.subscribe(EventTypes.TRANSCRIPT_UPDATED, dashboard_websocket_consumer)
    event_bus.subscribe(EventTypes.LEAD_CREATED, dashboard_websocket_consumer)
    event_bus.subscribe(EventTypes.APPOINTMENT_BOOKED, dashboard_websocket_consumer)
