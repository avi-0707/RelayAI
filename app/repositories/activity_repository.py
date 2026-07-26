from sqlalchemy.ext.asyncio import AsyncSession
from app.models.activity import Activity
from app.repositories.base_repository import BaseTenantRepository

class ActivityRepository(BaseTenantRepository[Activity]):
    def __init__(self, db: AsyncSession):
        super().__init__(Activity, db)
