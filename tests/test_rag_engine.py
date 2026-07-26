import asyncio
from app.services.rag_service import rag_service
from app.core.tenant import set_current_tenant_id

def test_tenant_isolation_on_retrieval():
    async def _test():
        set_current_tenant_id("tenant_alpha")
        doc_alpha = await rag_service.ingest_document(
            filename="alpha_secret_specs.txt",
            file_type="txt",
            content_bytes=b"Alpha confidential project details: Apex Tower price is 2.5Cr.",
            business_id="tenant_alpha"
        )
        assert doc_alpha["status"] == "ready"

        set_current_tenant_id("tenant_beta")
        res_beta = await rag_service.query_knowledge(
            query="Apex Tower price",
            top_k=3,
            business_id="tenant_beta"
        )
        for chunk in res_beta:
            assert chunk["source_filename"] != "alpha_secret_specs.txt"

        res_alpha = await rag_service.query_knowledge(
            query="Apex Tower price",
            top_k=3,
            business_id="tenant_alpha"
        )
        assert len(res_alpha) > 0
        assert res_alpha[0]["source_filename"] == "alpha_secret_specs.txt"

    asyncio.run(_test())

def test_hybrid_search_scoring():
    async def _test():
        set_current_tenant_id("tenant_gamma")
        await rag_service.ingest_document(
            filename="pricing_policy.pdf",
            file_type="pdf",
            content_bytes=b"Standard unit booking deposit fee is 500000 INR. Cancellation period is 14 days.",
            business_id="tenant_gamma"
        )

        results = await rag_service.query_knowledge(
            query="booking deposit fee",
            top_k=1,
            business_id="tenant_gamma"
        )
        assert len(results) == 1
        assert "booking deposit fee" in results[0]["text_content"].lower()
        assert results[0]["score"] > 0.2
    asyncio.run(_test())
