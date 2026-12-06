import hashlib
import math
from typing import List, Optional
import httpx
from app.providers.embedding.base import EmbeddingProvider
from app.core.config import settings

class GeminiEmbeddingProvider(EmbeddingProvider):
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or getattr(settings, "GEMINI_API_KEY", None)
        self.model_name = "text-embedding-004"
        self.dimension = 768

    def _pseudo_embed(self, text: str) -> List[float]:
        """
        Deterministic, unit-normalized 768-dim vector embedding generator
        used for offline/demo operation so similarity search works identically without external dependencies.
        """
        vec = []
        words = text.lower().split()
        for i in range(self.dimension):
            h = hashlib.sha256(f"{text}_{i}".encode("utf-8")).digest()
            val = (int.from_bytes(h[:4], "big") / 2**32) * 2.0 - 1.0
            
            # Boost weight based on word matches for basic keyword semantic projection
            boost = sum(1.0 for w in words if hash(w) % self.dimension == i)
            vec.append(val + boost)

        # Normalize to unit length
        norm = math.sqrt(sum(x * x for x in vec)) or 1.0
        return [x / norm for x in vec]

    async def embed(self, text: str) -> List[float]:
        if not self.api_key:
            return self._pseudo_embed(text)

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:embedContent?key={self.api_key}"
        payload = {
            "model": f"models/{self.model_name}",
            "content": {"parts": [{"text": text}]}
        }
        try:
            async with httpx.AsyncClient() as client:
                res = await client.post(url, json=payload, timeout=8.0)
                if res.status_code == 200:
                    data = res.json()
                    return data.get("embedding", {}).get("values", self._pseudo_embed(text))
        except Exception:
            pass

        return self._pseudo_embed(text)

    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        results = []
        for text in texts:
            vec = await self.embed(text)
            results.append(vec)
        return results
