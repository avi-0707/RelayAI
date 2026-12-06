from fastapi import APIRouter
from typing import Dict, Any

router = APIRouter(prefix="/features", tags=["Feature Flags"])

# RC1 Default Feature Flags
FEATURE_FLAGS = {
    "website_demo": True,
    "roi_calculator": True,
    "executive_reports": False,
    "sdk_v2_beta": False,
    "experimental_ai_models": False,
    "ab_test_hero_copy": "v2"
}

@router.get("/")
async def get_feature_flags() -> Dict[str, Any]:
    """
    Returns the current state of feature flags for the application.
    Allows enabling/disabling features without redeploying.
    """
    return FEATURE_FLAGS

@router.post("/{feature_id}")
async def toggle_feature(feature_id: str, enabled: bool) -> Dict[str, Any]:
    """
    Toggles a specific feature flag.
    """
    if feature_id in FEATURE_FLAGS:
        FEATURE_FLAGS[feature_id] = enabled
        return {"status": "success", "feature": feature_id, "state": enabled}
    return {"status": "error", "message": "Feature flag not found"}
