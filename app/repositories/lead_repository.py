from sqlalchemy.ext.asyncio import AsyncSession
from app.models.lead import Lead
from app.repositories.base_repository import BaseTenantRepository

class LeadRepository(BaseTenantRepository[Lead]):
    def __init__(self, db: AsyncSession):
        super().__init__(Lead, db)
