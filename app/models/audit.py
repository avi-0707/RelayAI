from sqlalchemy import Column, String, JSON, ForeignKey
from app.models.base import BaseModel

class AuditLog(BaseModel):
    __tablename__ = "audit_logs"

    actor_user_id = Column(String, nullable=True)
    actor_email = Column(String, nullable=True)
    business_id = Column(String, ForeignKey("businesses.id"), nullable=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    resource = Column(String, nullable=False) # lead, call, agent, knowledge, settings
    action = Column(String, nullable=False) # create, update, delete, trigger_call
    before_json = Column(JSON, nullable=True)
    after_json = Column(JSON, nullable=True)
