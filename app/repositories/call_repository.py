from sqlalchemy.ext.asyncio import AsyncSession
from app.models.call import Call
from app.repositories.base_repository import BaseTenantRepository

class CallRepository(BaseTenantRepository[Call]):
    def __init__(self, db: AsyncSession):
        super().__init__(Call, db)
