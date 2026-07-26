import uvicorn
import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import engine, Base
from app.core.tenant import set_current_tenant_id
from app.api.v1.router import api_router
from app.websocket.manager import ws_manager
from app.events.consumers import register_consumers

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Multi-Tenant Middleware (Automatic Tenant Scoping)
@app.middleware("http")
async def tenant_middleware(request: Request, call_next):
    # Extract Tenant ID from Auth token or header
    tenant_id = request.headers.get("X-Tenant-ID", "biz_demo_101")
    set_current_tenant_id(tenant_id)
    response = await call_next(request)
    return response

# Mount API Routers under /api/v1
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.on_event("startup")
async def on_startup():
    # Register event consumers (Analytics, Notifications, CRM, WebSockets)
    register_consumers()
    # Safely attempt DB tables creation (handles local development gracefully if Postgres is starting)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception as e:
        logger.warning(f"Database connection deferred (Docker/Local DB startup): {e}")

@app.get("/")
async def root():
    return {
        "app": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "healthy",
        "docs": "/docs"
    }

@app.websocket("/ws/dashboard/live")
async def websocket_dashboard_live(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
