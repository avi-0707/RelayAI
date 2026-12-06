import uuid
from typing import Dict, Any, Optional

class AgentService:
    @staticmethod
    def create_agent_config(business_id: str, name: str, industry: str, prompt: str, voice_id: str = "Maya-Neural-v3") -> Dict[str, Any]:
        return {
            "id": f"agent_{uuid.uuid4().hex[:10]}",
            "business_id": business_id,
            "name": name,
            "industry": industry,
            "voice_id": voice_id,
            "language": "en-US",
            "system_prompt": prompt,
            "greeting": f"Hello! I am {name}, your virtual receptionist.",
            "qualification_questions": [
                {"question": "What budget range are you aiming for?", "key": "budget"},
                {"question": "How quickly are you looking to move forward?", "key": "timeline"}
            ],
            "is_active": True
        }
