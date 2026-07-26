from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from app.services.rag_service import rag_service

router = APIRouter(prefix="/knowledge", tags=["Knowledge Base RAG Engine"])

class QueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = 3

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename missing")

    contents = await file.read()
    file_ext = file.filename.split(".")[-1] if "." in file.filename else "txt"
    
    try:
        doc = await rag_service.ingest_document(
            filename=file.filename,
            file_type=file_ext,
            content_bytes=contents
        )
        return {"status": "success", "document": doc}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/documents")
async def list_documents():
    docs = await rag_service.list_documents()
    return docs

@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    success = await rag_service.delete_document(doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found or access denied")
    return {"status": "success", "deleted_document_id": doc_id}

@router.post("/query")
async def query_knowledge_base(req: QueryRequest):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query string cannot be empty")

    results = await rag_service.query_knowledge(
        query=req.query,
        top_k=req.top_k or 3
    )
    return {"query": req.query, "results": results}
