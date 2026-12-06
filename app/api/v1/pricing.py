from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Dict, Any
from app.core.database import get_db
from app.models.pricing_config import PricingConfiguration

router = APIRouter(prefix="/pricing", tags=["Pricing Engine"])

async def get_db_pricing(db: AsyncSession) -> Dict[str, Any]:
    result = await db.execute(select(PricingConfiguration).order_by(PricingConfiguration.created_at.desc()).limit(1))
    config = result.scalar_one_or_none()
    
    if not config:
        # Fallback to hardcoded defaults if DB is empty
        config = PricingConfiguration()
        db.add(config)
        await db.commit()
        await db.refresh(config)

    return {
        "telephony": {
            "providers": {
                "twilio": { "us": config.telephony_cost },
                "vobiz": { "us": config.telephony_cost - 0.005 }
            }
        },
        "voice_engine": {
            "providers": {
                "vapi": { "perMinute": config.ai_cost * 10 },
                "livekit": { "perMinute": config.ai_cost * 4 }
            }
        },
        "ai_models": {
            "providers": {
                "openai": { "gpt4o_realtime": 0.03, "gpt4o_mini": config.ai_cost },
                "groq": { "llama3_70b": 0.002 }
            }
        },
        "platform": {
            "profitMarginPercent": config.profit_margin,
            "hostingOverheadPerCall": config.hosting_cost
        }
    }

@router.get("/public")
async def get_public_pricing(db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    return await get_db_pricing(db)

@router.get("/admin")
async def get_admin_pricing(db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    return await get_db_pricing(db)

from pydantic import BaseModel
class PricingUpdate(BaseModel):
    telephony_cost: float
    ai_cost: float
    profit_margin: float

@router.post("/admin")
async def update_admin_pricing(update: PricingUpdate, db: AsyncSession = Depends(get_db)):
    config = PricingConfiguration(
        telephony_cost=update.telephony_cost,
        ai_cost=update.ai_cost,
        profit_margin=update.profit_margin
    )
    db.add(config)
    await db.commit()
    return {"status": "success", "message": "Pricing updated dynamically"}
