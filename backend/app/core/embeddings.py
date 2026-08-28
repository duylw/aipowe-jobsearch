import os
import math
import hashlib
from typing import List, Optional, Union
import numpy as np

# Resolve models_cache folder inside project backend directory
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS_CACHE_DIR = os.path.join(BACKEND_DIR, "models_cache")
os.makedirs(MODELS_CACHE_DIR, exist_ok=True)


class EmbeddingClient:
    """
    Singleton AI Embedding Client using FastEmbed (ONNX) with local project caching
    and zero-crash deterministic offline fallback.
    """

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.cache_dir = MODELS_CACHE_DIR
        self._model = None
        self._is_fallback = False

    def _get_model(self):
        if self._model is None and not self._is_fallback:
            try:
                from fastembed import TextEmbedding
                self._model = TextEmbedding(
                    model_name=self.model_name,
                    cache_dir=self.cache_dir
                )
            except Exception:
                self._is_fallback = True
                self._model = None
        return self._model

    def _fallback_embed(self, text: str, dim: int = 384) -> np.ndarray:
        """Deterministic term-frequency semantic hash fallback for offline/CI."""
        words = text.lower().split()
        vec = np.zeros(dim, dtype=np.float32)
        if not words:
            return vec
        for word in words:
            h = int(hashlib.md5(word.encode("utf-8")).hexdigest(), 16)
            idx = h % dim
            weight = 1.0 + (len(word) / 10.0)
            vec[idx] += weight
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec

    def embed_text(self, text: str) -> np.ndarray:
        """Generates a normalized 1D embedding vector for a single text."""
        model = self._get_model()
        if model is not None:
            try:
                embeddings = list(model.embed([text]))
                if embeddings:
                    vec = np.array(embeddings[0], dtype=np.float32)
                    norm = np.linalg.norm(vec)
                    return vec / norm if norm > 0 else vec
            except Exception:
                pass
        return self._fallback_embed(text)

    def embed_batch(self, texts: List[str]) -> List[np.ndarray]:
        """Generates normalized embedding vectors for a list of texts."""
        if not texts:
            return []
        model = self._get_model()
        if model is not None:
            try:
                embeddings = list(model.embed(texts))
                results = []
                for emb in embeddings:
                    vec = np.array(emb, dtype=np.float32)
                    norm = np.linalg.norm(vec)
                    results.append(vec / norm if norm > 0 else vec)
                return results
            except Exception:
                pass
        return [self._fallback_embed(t) for t in texts]

    @staticmethod
    def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Computes Cosine Similarity between two vectors in range [-1.0, 1.0]."""
        dot = float(np.dot(vec1, vec2))
        norm1 = float(np.linalg.norm(vec1))
        norm2 = float(np.linalg.norm(vec2))
        if norm1 == 0.0 or norm2 == 0.0:
            return 0.0
        return max(-1.0, min(1.0, dot / (norm1 * norm2)))


# Singleton Instance
_embedding_client: Optional[EmbeddingClient] = None


def get_embedding_client() -> EmbeddingClient:
    global _embedding_client
    if _embedding_client is None:
        _embedding_client = EmbeddingClient()
    return _embedding_client
