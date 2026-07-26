import logging
from typing import Dict, List, Any
from app.voice_engine.plugins.base import VoiceEnginePlugin

logger = logging.getLogger("relayai.voice_engine.registry")

class PluginRegistry:
    def __init__(self):
        self._plugins: Dict[str, VoiceEnginePlugin] = {}

    def register(self, plugin: VoiceEnginePlugin):
        self._plugins[plugin.name] = plugin
        logger.info(f"Registered voice engine plugin: {plugin.name}")

    def get_plugin(self, name: str) -> VoiceEnginePlugin:
        return self._plugins.get(name)

    def get_all_tools(self, enabled_plugin_names: List[str], context: Dict[str, Any]) -> List[Any]:
        tools = []
        for name in enabled_plugin_names:
            plugin = self._plugins.get(name)
            if plugin:
                try:
                    plugin_tools = plugin.get_tools(context)
                    tools.extend(plugin_tools)
                except Exception as e:
                    logger.error(f"Error loading tools for plugin {name}: {e}")
        return tools

# Global singleton registry instance
plugin_registry = PluginRegistry()

# Auto-register all default plugins
from app.voice_engine.plugins.calendar import CalendarPlugin
from app.voice_engine.plugins.appointment import AppointmentPlugin
from app.voice_engine.plugins.crm import CRMPlugin
from app.voice_engine.plugins.transfer import TransferPlugin
from app.voice_engine.plugins.rag import RagPlugin
from app.voice_engine.plugins.sms import SMSPlugin
from app.voice_engine.plugins.email import EmailPlugin

plugin_registry.register(CalendarPlugin())
plugin_registry.register(AppointmentPlugin())
plugin_registry.register(CRMPlugin())
plugin_registry.register(TransferPlugin())
plugin_registry.register(RagPlugin())
plugin_registry.register(SMSPlugin())
plugin_registry.register(EmailPlugin())
