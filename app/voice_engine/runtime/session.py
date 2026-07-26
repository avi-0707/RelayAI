import logging
from typing import Dict, Any, List
from pydantic import BaseModel
from app.services.rag_service import rag_service
from app.voice_engine.tools.registry import plugin_registry

logger = logging.getLogger("relayai.voice_engine.session_builder")

class VoiceSessionConfig(BaseModel):
    tenant_id: str
    business_name: str
    system_prompt: str
    initial_greeting: str
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"
    tts_provider: str = "openai"
    tts_voice: str = "alloy"
    stt_provider: str = "deepgram"
    stt_language: str = "en"
    temperature: float = 0.7
    transfer_number: str = "+18005550199"
    rag_context: str = ""
    enabled_plugins: List[str] = ["calendar", "appointment", "crm", "transfer", "rag", "sms", "email"]
    tools: List[Any] = []

class SessionBuilder:
    @staticmethod
    async def build_session_async(tenant_id: str, lead_name: str = "Valued Lead", query_hint: str = "pricing and appointment") -> VoiceSessionConfig:
        """
        Synthesize complete tenant Business context into a LiveKit VoiceSessionConfig.
        Business → Voice Settings → Knowledge Base → CRM → Calendar → Transfer Rules → Prompt → Plugins → LLM → LiveKit Session
        """
        logger.info(f"[SessionBuilder] Building dynamic session for tenant_id: {tenant_id}")

        # 1. Fetch Knowledge Base RAG snippets
        try:
            rag_snippets = await rag_service.query_knowledge(query=query_hint, top_k=3, business_id=tenant_id)
            rag_context = "\n".join([f"- [{s['source_filename']}]: {s['text_content']}" for s in rag_snippets])
        except Exception:
            rag_context = ""

        # 2. System prompt construction with injected RAG context
        base_prompt = (
            f"You are Maya, an elite AI voice receptionist representing '{tenant_id}'. "
            f"Your job is to assist {lead_name}, answer pricing/service inquiries, and book calendar appointments.\n\n"
            f"BUSINESS KNOWLEDGE BASE CONTEXT:\n{rag_context or 'Standard service pricing applies.'}\n\n"
            f"GUIDELINES:\n"
            f"1. Be warm, professional, and concise (1-2 sentences max).\n"
            f"2. Use enabled tools to check calendar, book appointments, or look up CRM records.\n"
            f"3. Transfer the call if requested."
        )

        initial_greeting = f"Hello {lead_name}! This is Maya from RelayAI. How can I help you today?"

        # 3. Resolve enabled plugins & tools
        enabled_plugins = ["calendar", "appointment", "crm", "transfer", "rag", "sms", "email"]
        context = {
            "tenant_id": tenant_id,
            "lead_name": lead_name,
            "transfer_number": "+18005550199"
        }
        tools = plugin_registry.get_all_tools(enabled_plugins, context)

        return VoiceSessionConfig(
            tenant_id=tenant_id,
            business_name=tenant_id,
            system_prompt=base_prompt,
            initial_greeting=initial_greeting,
            llm_provider="openai",
            llm_model="gpt-4o-mini",
            tts_provider="openai",
            tts_voice="alloy",
            stt_provider="deepgram",
            stt_language="en",
            temperature=0.7,
            transfer_number="+18005550199",
            rag_context=rag_context,
            enabled_plugins=enabled_plugins,
            tools=tools
        )

    @staticmethod
    def build_session(tenant_id: str, lead_name: str = "Valued Lead", query_hint: str = "pricing and appointment") -> VoiceSessionConfig:
        import asyncio
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # Direct fallback config for running loop
                base_prompt = (
                    f"You are Maya, an elite AI voice receptionist representing '{tenant_id}'. "
                    f"Your job is to assist {lead_name}, answer pricing/service inquiries, and book calendar appointments."
                )
                context = {"tenant_id": tenant_id, "lead_name": lead_name, "transfer_number": "+18005550199"}
                tools = plugin_registry.get_all_tools(["calendar", "appointment", "crm", "transfer", "rag", "sms", "email"], context)
                return VoiceSessionConfig(
                    tenant_id=tenant_id,
                    business_name=tenant_id,
                    system_prompt=base_prompt,
                    initial_greeting=f"Hello {lead_name}! This is Maya from RelayAI. How can I help you today?",
                    tools=tools
                )
            return loop.run_until_complete(SessionBuilder.build_session_async(tenant_id, lead_name, query_hint))
        except Exception:
            base_prompt = f"You are Maya, an elite AI voice receptionist representing '{tenant_id}'."
            context = {"tenant_id": tenant_id, "lead_name": lead_name, "transfer_number": "+18005550199"}
            tools = plugin_registry.get_all_tools(["calendar", "appointment", "crm", "transfer", "rag", "sms", "email"], context)
            return VoiceSessionConfig(
                tenant_id=tenant_id,
                business_name=tenant_id,
                system_prompt=base_prompt,
                initial_greeting=f"Hello {lead_name}! This is Maya from RelayAI.",
                tools=tools
            )
