import logging
from typing import List, Dict, Any
from app.voice_engine.plugins.base import VoiceEnginePlugin
from app.services.rag_service import rag_service

logger = logging.getLogger("relayai.plugins.rag")

class RagPlugin(VoiceEnginePlugin):
    @property
    def name(self) -> str:
        return "rag"

    @property
    def description(self) -> str:
        return "Knowledge Base vector RAG retrieval for mid-call queries"

    def get_tools(self, context: Dict[str, Any]) -> List[Any]:
        tenant_id = context.get("tenant_id", "demo_business_123")

        def search_knowledge_base(query: str) -> Dict[str, Any]:
            """Query the business knowledge base for policy, pricing, or product details."""
            logger.info(f"[Plugin RAG] Mid-call search: '{query}' for tenant {tenant_id}")
            results = rag_service.query_knowledge(tenant_id, query, top_k=2)
            context_text = "\n".join([f"[{r['source_filename']}]: {r['text']}" for r in results])
            return {
                "query": query,
                "snippets_found": len(results),
                "context": context_text or "No matching documentation found."
            }

        return [search_knowledge_base]
