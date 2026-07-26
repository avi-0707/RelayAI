from fastapi import APIRouter
from app.api.v1 import auth, leads, calls, agents, webhooks, dashboard, events, activities, simulate, knowledge, billing, vapi_server, connect, ingest, pricing, features, founder

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(leads.router)
api_router.include_router(calls.router)
api_router.include_router(agents.router)
api_router.include_router(webhooks.router)
api_router.include_router(dashboard.router)
api_router.include_router(events.router)
api_router.include_router(activities.router)
api_router.include_router(simulate.router)
api_router.include_router(knowledge.router)
api_router.include_router(billing.router)
api_router.include_router(vapi_server.router)
api_router.include_router(connect.router)
api_router.include_router(ingest.router)
api_router.include_router(pricing.router)
api_router.include_router(features.router)
api_router.include_router(founder.router)
