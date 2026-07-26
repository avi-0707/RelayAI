from sqlalchemy import Column, String, Integer, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class AgentVersion(BaseModel):
    __tablename__ = "agent_versions"

    agent_id = Column(String, ForeignKey("agents.id"), nullable=False)
    version_number = Column(Integer, nullable=False, default=1)
    system_prompt = Column(String, nullable=False)
    voice_id = Column(String, nullable=True)
    qualification_questions_json = Column(JSON, nullable=True)
    created_by_user_id = Column(String, nullable=True)
    change_summary = Column(String, nullable=True)

    business_id = Column(String, ForeignKey("businesses.id"), nullable=False)
