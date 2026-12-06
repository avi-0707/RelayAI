from abc import ABC, abstractmethod
from typing import List, Any, Dict

class VoiceEnginePlugin(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Plugin unique name"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Plugin human readable description"""
        pass

    @abstractmethod
    def get_tools(self, context: Dict[str, Any]) -> List[Any]:
        """Return list of LiveKit function tools for this plugin given call context"""
        pass
