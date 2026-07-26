import hashlib
import math
import uuid
import time
from typing import List, Dict, Any, Optional
from app.providers.factory import ProviderFactory
from app.core.tenant import get_current_tenant_id
from app.events.bus import event_bus
from app.events.events import EventTypes

QUERY_CACHE: Dict[str, Dict[str, Any]] = {}
CACHE_TTL_SECONDS = 300

DOCUMENTS_STORE: Dict[str, Dict[str, Any]] = {}
CHUNKS_STORE: List[Dict[str, Any]] = []

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    n1 = math.sqrt(sum(a * a for a in v1))
    n2 = math.sqrt(sum(b * b for b in v2))
    return dot / (n1 * n2) if (n1 and n2) else 0.0

class RagService:
    def __init__(self):
        self.embedding_provider = ProviderFactory.get_embedding_provider()

    async def ingest_document(
        self,
        filename: str,
        file_type: str,
        content_bytes: bytes,
        business_id: Optional[str] = None
    ) -> Dict[str, Any]:
        tenant_id = business_id or get_current_tenant_id()
        
        ext = file_type.lower().replace(".", "")
        if ext not in ["pdf", "docx", "txt"]:
            raise ValueError(f"Unsupported file format '.{ext}'. Supported formats: PDF, DOCX, TXT")
        
        if len(content_bytes) > 10 * 1024 * 1024:
            raise ValueError("File size exceeds maximum limit of 10MB.")

        doc_id = f"doc_{uuid.uuid4().hex[:10]}"
        
        raw_text = content_bytes.decode("utf-8", errors="ignore")
        if not raw_text.strip():
            raw_text = f"Sample text content extracted from {filename} for tenant {tenant_id}."

        chunk_size = 2000
        overlap = 200
        chunks_text = []
        start = 0
        while start < len(raw_text):
            end = start + chunk_size
            chunk_str = raw_text[start:end]
            if chunk_str.strip():
                chunks_text.append(chunk_str)
            start += (chunk_size - overlap)

        created_chunks = []
        for idx, c_text in enumerate(chunks_text):
            c_hash = hashlib.sha256(c_text.encode("utf-8")).hexdigest()[:16]
            vector = await self.embedding_provider.embed(c_text)
            
            chunk_record = {
                "id": f"chunk_{uuid.uuid4().hex[:10]}",
                "document_id": doc_id,
                "business_id": tenant_id,
                "chunk_index": idx,
                "text_content": c_text,
                "vector_embedding": vector,
                "token_count": len(c_text.split()),
                "embedding_model": "text-embedding-004",
                "content_hash": c_hash,
                "is_active": True,
                "filename": filename
            }
            CHUNKS_STORE.append(chunk_record)
            created_chunks.append(chunk_record)

        doc_record = {
            "id": doc_id,
            "business_id": tenant_id,
            "filename": filename,
            "file_type": ext,
            "storage_url": f"s3://relayai-kb/{tenant_id}/{doc_id}/{filename}",
            "status": "ready",
            "chunk_count": len(created_chunks),
            "version": 1,
            "created_at": "Just now"
        }
        DOCUMENTS_STORE[doc_id] = doc_record

        await event_bus.publish(EventTypes.TRANSCRIPT_UPDATED, {
            "event_type": "KNOWLEDGE_DOCUMENT_READY",
            "tenant_id": tenant_id,
            "document": doc_record
        })

        return doc_record

    async def seed_demo_knowledge(self, business_id: str = "biz_demo_101") -> List[Dict[str, Any]]:
        sample_doc_1 = (
            "Apex Luxury Properties 3BHK Corner Suites Pricing & Policy 2026:\n"
            "Unit 402 and Unit 504 starting price is ₹1.45Cr. Initial booking deposit is ₹5.0L.\n"
            "Amenities include private sky balcony, infinity pool access, and 2 dedicated basement parking slots.\n"
            "Visiting Hours for private tours: Monday to Sunday, 10:00 AM to 6:00 PM."
        ).encode("utf-8")

        sample_doc_2 = (
            "RelayAI Voice Receptionist Cancellation & Refund Terms:\n"
            "Site visit appointments can be rescheduled up to 2 hours prior to scheduled slot without penalty.\n"
            "Contact sales representative directly at +91 98765 00000 for emergency transfers."
        ).encode("utf-8")

        d1 = await self.ingest_document("Apex_Luxury_Properties_Pricing_Guide.pdf", "pdf", sample_doc_1, business_id=business_id)
        d2 = await self.ingest_document("Booking_Policy_2026.txt", "txt", sample_doc_2, business_id=business_id)
        return [d1, d2]

    async def list_documents(self, business_id: Optional[str] = None) -> List[Dict[str, Any]]:
        tenant_id = business_id or get_current_tenant_id()
        
        tenant_docs = [d for d in DOCUMENTS_STORE.values() if d["business_id"] == tenant_id]
        if not tenant_docs and tenant_id == "biz_demo_101":
            await self.seed_demo_knowledge(tenant_id)
            tenant_docs = [d for d in DOCUMENTS_STORE.values() if d["business_id"] == tenant_id]

        return tenant_docs

    async def delete_document(self, document_id: str, business_id: Optional[str] = None) -> bool:
        tenant_id = business_id or get_current_tenant_id()
        if document_id in DOCUMENTS_STORE and DOCUMENTS_STORE[document_id]["business_id"] == tenant_id:
            del DOCUMENTS_STORE[document_id]
            for c in CHUNKS_STORE:
                if c["document_id"] == document_id:
                    c["is_active"] = False
            return True
        return False

    async def query_knowledge(
        self,
        query: str,
        top_k: int = 3,
        business_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        tenant_id = business_id or get_current_tenant_id()
        
        cache_key = f"{tenant_id}:{query.lower().strip()}"
        if cache_key in QUERY_CACHE:
            cached = QUERY_CACHE[cache_key]
            if time.time() - cached["timestamp"] < CACHE_TTL_SECONDS:
                return cached["results"]

        query_vec = await self.embedding_provider.embed(query)
        query_words = set(query.lower().split())

        # 1. STRICT TENANT ISOLATION FIRST
        tenant_chunks = [
            c for c in CHUNKS_STORE 
            if c["business_id"] == tenant_id and c.get("is_active", True)
        ]

        if not tenant_chunks and tenant_id == "biz_demo_101":
            await self.seed_demo_knowledge(tenant_id)
            tenant_chunks = [
                c for c in CHUNKS_STORE 
                if c["business_id"] == tenant_id and c.get("is_active", True)
            ]

        # 2. Hybrid Search Scoring (Vector similarity + Keyword match)
        scored_results = []
        for chunk in tenant_chunks:
            vec_score = max(0.0, cosine_similarity(query_vec, chunk["vector_embedding"]))
            
            chunk_words = set(chunk["text_content"].lower().split())
            keyword_overlap = len(query_words.intersection(chunk_words))
            keyword_score = keyword_overlap / max(len(query_words), 1)

            final_score = (vec_score * 0.5) + (keyword_score * 0.5)
            
            scored_results.append({
                "chunk_id": chunk["id"],
                "document_id": chunk["document_id"],
                "source_filename": chunk["filename"],
                "chunk_index": chunk["chunk_index"],
                "text_content": chunk["text_content"],
                "score": round(final_score, 4)
            })

        scored_results.sort(key=lambda x: x["score"], reverse=True)
        top_results = scored_results[:top_k]

        QUERY_CACHE[cache_key] = {
            "timestamp": time.time(),
            "results": top_results
        }

        return top_results

rag_service = RagService()
