import asyncio
import logging
from typing import Dict, List, Callable, Awaitable, Any

logger = logging.getLogger(__name__)

EventHandler = Callable[[Dict[str, Any]], Awaitable[None]]

class EventBus:
    def __init__(self):
        self._subscribers: Dict[str, List[EventHandler]] = {}

    def subscribe(self, event_type: str, handler: EventHandler):
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)

    async def publish(self, event_type: str, payload: Dict[str, Any]):
        logger.info(f"[EventBus] Publishing event: {event_type}")
        handlers = self._subscribers.get(event_type, [])
        if not handlers:
            return

        # Execute all subscribed consumers concurrently without blocking publisher
        tasks = [asyncio.create_task(handler(payload)) for handler in handlers]
        await asyncio.gather(*tasks, return_exceptions=True)

event_bus = EventBus()
