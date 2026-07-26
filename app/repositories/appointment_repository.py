from sqlalchemy.ext.asyncio import AsyncSession
from app.models.appointment import Appointment
from app.repositories.base_repository import BaseTenantRepository

class AppointmentRepository(BaseTenantRepository[Appointment]):
    def __init__(self, db: AsyncSession):
        super().__init__(Appointment, db)
