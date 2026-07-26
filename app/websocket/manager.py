import json
import logging
from typing import List, Dict
from fastapi import WebSocket

logger = logging.getLogger("relayai.websocket")

class ConnectionManager:
    def __init__(self):
        self.tenant_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, tenant_id: str = "biz_demo_101"):
        await websocket.accept()
        if tenant_id not in self.tenant_connections:
            self.tenant_connections[tenant_id] = []
        self.tenant_connections[tenant_id].append(websocket)
        logger.info(f"WebSocket Client Connected for Tenant '{tenant_id}'. Total connections in tenant: {len(self.tenant_connections[tenant_id])}")

    def disconnect(self, websocket: WebSocket, tenant_id: str = "biz_demo_101"):
        if tenant_id in self.tenant_connections and websocket in self.tenant_connections[tenant_id]:
            self.tenant_connections[tenant_id].remove(websocket)
            logger.info(f"WebSocket Client Disconnected from Tenant '{tenant_id}'")

    async def broadcast_to_tenant(self, tenant_id: str, event_type: str, data: dict):
        """
        Broadcast JSON payload packet ONLY to clients connected under the specified tenant_id.
        Strict tenant boundary isolation.
        """
        connections = self.tenant_connections.get(tenant_id, [])
        if not connections:
            return

        packet = {
            "type": event_type,
            "tenant_id": tenant_id,
            "payload": data
        }
        message = json.dumps(packet)
        disconnected = []

        for connection in connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Error sending websocket message to tenant '{tenant_id}': {e}")
                disconnected.append(connection)

        for conn in disconnected:
            self.disconnect(conn, tenant_id)

ws_manager = ConnectionManager()
