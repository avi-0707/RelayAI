from sqlalchemy import Column, String, Integer, ForeignKey, Text, Boolean, JSON, Index
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class KnowledgeDocument(BaseModel):
    __tablename__ = "knowledge_documents"

    business_id = Column(String, ForeignKey("businesses.id"), nullable=False, index=True)
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False) # "pdf" | "docx" | "txt"
    storage_url = Column(String, nullable=True)
    status = Column(String, nullable=False, default="processing") # "processing" | "ready" | "failed"
    chunk_count = Column(Integer, default=0)
    version = Column(Integer, default=1)

    chunks = relationship("KnowledgeChunk", back_populates="document", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_doc_tenant", "business_id", "id"),
    )

class KnowledgeChunk(BaseModel):
    __tablename__ = "knowledge_chunks"

    document_id = Column(String, ForeignKey("knowledge_documents.id"), nullable=False, index=True)
    business_id = Column(String, ForeignKey("businesses.id"), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False)
    text_content = Column(Text, nullable=False)
    vector_embedding = Column(JSON, nullable=True) # Stores list of float floats: [0.012, -0.045, ...]
    token_count = Column(Integer, default=0)
    embedding_model = Column(String, default="text-embedding-004")
    content_hash = Column(String, nullable=True, index=True)
    is_active = Column(Boolean, default=True)

    document = relationship("KnowledgeDocument", back_populates="chunks")

    __table_args__ = (
        Index("idx_chunk_tenant_doc", "business_id", "document_id"),
    )

# Backward-compatibility alias models
class KnowledgeBase(BaseModel):
    __tablename__ = "knowledge_bases"

    title = Column(String, nullable=False)
    category = Column(String, nullable=False, default="General")
    current_version = Column(Integer, default=1)
    business_id = Column(String, ForeignKey("businesses.id"), nullable=True)

    versions = relationship("KnowledgeBaseVersion", back_populates="knowledge_base", cascade="all, delete-orphan")

class KnowledgeBaseVersion(BaseModel):
    __tablename__ = "knowledge_base_versions"

    knowledge_base_id = Column(String, ForeignKey("knowledge_bases.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    created_by_user = Column(String, nullable=True)
    change_summary = Column(String, nullable=True)

    knowledge_base = relationship("KnowledgeBase", back_populates="versions")
