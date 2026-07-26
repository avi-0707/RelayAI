import uuid
from typing import TypeVar, Generic, Type, List, Optional, Any, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.tenant import get_current_tenant_id, get_current_user_id
from app.models.audit import AuditLog

ModelType = TypeVar("ModelType", bound=Any)

class BaseTenantRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], db: AsyncSession):
        self.model = model
        self.db = db

    def _get_tenant_id(self) -> str:
        return get_current_tenant_id()

    async def get_all(self, limit: int = 50, offset: int = 0) -> List[ModelType]:
        tenant_id = self._get_tenant_id()
        query = select(self.model)
        
        # Enforce tenant scoping if model contains business_id
        if hasattr(self.model, "business_id"):
            query = query.where(self.model.business_id == tenant_id)
            
        if hasattr(self.model, "created_at"):
            query = query.order_by(self.model.created_at.desc())

        query = query.limit(limit).offset(offset)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_by_id(self, entity_id: str) -> Optional[ModelType]:
        tenant_id = self._get_tenant_id()
        try:
            uid = uuid.UUID(entity_id) if isinstance(entity_id, str) and len(entity_id) == 36 else entity_id
        except ValueError:
            return None

        query = select(self.model).where(self.model.id == uid)
        if hasattr(self.model, "business_id"):
            query = query.where(self.model.business_id == tenant_id)

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def create(self, data: Dict[str, Any]) -> ModelType:
        tenant_id = self._get_tenant_id()
        
        # Auto-assign tenant_id if model accepts business_id and not specified
        if hasattr(self.model, "business_id") and "business_id" not in data:
            data["business_id"] = tenant_id

        instance = self.model(**data)
        self.db.add(instance)
        await self.db.flush()
        await self.db.refresh(instance)

        # Audit log entry creation
        await self._log_audit("create", resource=self.model.__tablename__, after_data=data)
        return instance

    async def update(self, entity_id: str, update_data: Dict[str, Any]) -> Optional[ModelType]:
        instance = await self.get_by_id(entity_id)
        if not instance:
            return None

        before_data = {c.name: getattr(instance, c.name) for c in instance.__table__.columns if hasattr(instance, c.name)}
        for key, value in update_data.items():
            if value is not None and hasattr(instance, key):
                setattr(instance, key, value)

        await self.db.flush()
        await self.db.refresh(instance)

        await self._log_audit("update", resource=self.model.__tablename__, before_data=before_data, after_data=update_data)
        return instance

    async def delete(self, entity_id: str) -> bool:
        instance = await self.get_by_id(entity_id)
        if not instance:
            return False

        await self._log_audit("delete", resource=self.model.__tablename__, before_data={"id": str(entity_id)})
        await self.db.delete(instance)
        await self.db.flush()
        return True

    async def _log_audit(self, action: str, resource: str, before_data: Optional[Dict] = None, after_data: Optional[Dict] = None):
        try:
            audit = AuditLog(
                actor_user_id=get_current_user_id() or "system",
                business_id=self._get_tenant_id(),
                resource=resource,
                action=action,
                before_json=before_data,
                after_json=after_data
            )
            self.db.add(audit)
        except Exception:
            pass # Non-blocking audit log catch
