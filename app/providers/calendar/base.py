from abc import ABC, abstractmethod
from typing import Dict, Any, List

class CalendarProvider(ABC):
    @abstractmethod
    async def create_event(self, summary: str, start_time: str, end_time: str, attendee_email: str) -> Dict[str, Any]:
        pass

    @abstractmethod
    async def check_availability(self, date_str: str) -> List[str]:
        pass
