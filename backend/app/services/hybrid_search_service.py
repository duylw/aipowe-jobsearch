from uuid import UUID
from typing import List, Dict, Any, Optional, Tuple
import numpy as np

from app.repositories.solr_repository import SolrRepository
from app.core.embeddings import EmbeddingClient, get_embedding_client
from app.services.cache_service import CacheService
from app.schemas.hybrid_search import HybridSearchRequest, HybridJobItem, HybridSearchResponse


class HybridSearchService:
    """
    Two-Stage Hybrid Search Service combining Solr BM25 Inverted Index,
    Dense Vector Semantic Similarity via Reciprocal Rank Fusion (RRF k=60),
    and Redis Cache-Aside acceleration.
    """

    def __init__(
        self,
        solr_repository: SolrRepository,
        embedding_client: Optional[EmbeddingClient] = None,
        cache_service: Optional[CacheService] = None,
    ):
        self.solr_repo = solr_repository
        self.embedder = embedding_client or get_embedding_client()
        self.cache_service = cache_service

    @staticmethod
    def calculate_rrf_scores(
        bm25_ranked_docs: List[Dict[str, Any]],
        dense_ranked_docs: List[Dict[str, Any]],
        k: int = 60,
    ) -> List[Dict[str, Any]]:
        """
        Pure Reciprocal Rank Fusion (RRF) algorithm:
        RRF_Score(d) = sum_{m in {BM25, Dense}} (1 / (k + rank_m(d)))
        """
        combined_map: Dict[str, Dict[str, Any]] = {}

        # 1. Process Solr BM25 Rankings (1-indexed)
        for rank, doc in enumerate(bm25_ranked_docs, start=1):
            doc_id = str(doc.get("id"))
            if doc_id not in combined_map:
                combined_map[doc_id] = {
                    "doc": doc,
                    "bm25_rank": rank,
                    "dense_rank": None,
                    "bm25_score": float(doc.get("score") or 0.0),
                    "semantic_similarity": None,
                    "rrf_score": 0.0,
                }
            else:
                combined_map[doc_id]["bm25_rank"] = rank
                combined_map[doc_id]["bm25_score"] = float(doc.get("score") or 0.0)

            combined_map[doc_id]["rrf_score"] += 1.0 / (k + rank)

        # 2. Process Dense Vector Rankings (1-indexed)
        for rank, doc in enumerate(dense_ranked_docs, start=1):
            doc_id = str(doc.get("id"))
            sim_score = float(doc.get("semantic_similarity") or 0.0)
            if doc_id not in combined_map:
                combined_map[doc_id] = {
                    "doc": doc,
                    "bm25_rank": None,
                    "dense_rank": rank,
                    "bm25_score": None,
                    "semantic_similarity": sim_score,
                    "rrf_score": 0.0,
                }
            else:
                combined_map[doc_id]["dense_rank"] = rank
                combined_map[doc_id]["semantic_similarity"] = sim_score

            combined_map[doc_id]["rrf_score"] += 1.0 / (k + rank)

        # 3. Sort descending by fused RRF score
        sorted_results = sorted(
            combined_map.values(),
            key=lambda x: x["rrf_score"],
            reverse=True
        )
        return sorted_results

    def search_hybrid(self, request: HybridSearchRequest) -> Tuple[HybridSearchResponse, str]:
        """
        Executes Two-Stage Hybrid Search with Redis Cache-Aside:
        1. Cache Check: Return cached response in < 2ms if hit.
        2. Candidate Retrieval: Fetch top N candidates from Solr BM25.
        3. Semantic Re-ranking: Embed query and candidates, compute Cosine Similarity.
        4. Rank Fusion: Combine rankings with RRF (k=60) and return top K items.
        5. Cache Write: Store results in Redis with 300s TTL.
        """
        # --- Redis Cache-Aside Lookup ---
        cache_key = (
            f"search:hybrid:{self.cache_service.generate_search_key(request.model_dump())}"
            if self.cache_service
            else None
        )

        if self.cache_service and cache_key:
            cached_data = self.cache_service.get(cache_key)
            if cached_data:
                return HybridSearchResponse.model_validate(cached_data), "HIT"

        # --- STAGE 1: Solr BM25 Candidate Retrieval ---
        solr_filters: Dict[str, Any] = {}
        if request.location:
            solr_filters["location"] = request.location
        if request.category:
            solr_filters["category"] = request.category
        if request.is_remote is not None:
            solr_filters["is_remote"] = request.is_remote
        if request.min_salary is not None:
            solr_filters["min_salary"] = request.min_salary
        if request.max_salary is not None:
            solr_filters["max_salary"] = request.max_salary

        solr_res = self.solr_repo.search_jobs(
            query=request.query,
            filters=solr_filters,
            sort="score desc, posted_at desc",
            page=1,
            page_size=request.candidate_limit,
            include_facets=False,
        )

        candidate_docs = solr_res.get("docs", [])

        # Fallback: if lexical match is empty, fetch recent active candidates
        if not candidate_docs:
            fallback_res = self.solr_repo.search_jobs(
                query=None,
                filters=solr_filters,
                sort="posted_at desc, id desc",
                page=1,
                page_size=min(50, request.candidate_limit),
                include_facets=False,
            )
            candidate_docs = fallback_res.get("docs", [])

        if not candidate_docs:
            empty_response = HybridSearchResponse(
                status="success",
                query=request.query,
                total_candidates=0,
                count=0,
                results=[],
            )
            return empty_response, "MISS"

        # --- STAGE 2: Dense Vector Semantic Similarity ---
        # 1. Embed user query
        query_vec = self.embedder.embed_text(request.query)

        # 2. Build representative text for each candidate
        candidate_texts = []
        for d in candidate_docs:
            skills_str = ", ".join(d.get("skills", []))
            desc_snip = (d.get("description") or "")[:250]
            candidate_texts.append(f"{d.get('title', '')}. Skills: {skills_str}. {desc_snip}")

        # 3. Batch embed candidates
        candidate_vectors = self.embedder.embed_batch(candidate_texts)

        # 4. Compute cosine similarity
        scored_candidates = []
        for doc, doc_vec in zip(candidate_docs, candidate_vectors):
            sim = self.embedder.cosine_similarity(query_vec, doc_vec)
            doc_copy = dict(doc)
            doc_copy["semantic_similarity"] = sim
            scored_candidates.append(doc_copy)

        # 5. Sort dense candidates by similarity descending
        dense_ranked_docs = sorted(
            scored_candidates,
            key=lambda x: x.get("semantic_similarity", 0.0),
            reverse=True
        )

        # --- STAGE 3: Reciprocal Rank Fusion (RRF k=60) ---
        fused_items = self.calculate_rrf_scores(
            bm25_ranked_docs=candidate_docs,
            dense_ranked_docs=dense_ranked_docs,
            k=request.rrf_k
        )

        # Take Top K
        top_k_fused = fused_items[:request.top_k]

        results: List[HybridJobItem] = []
        for item in top_k_fused:
            d = item["doc"]
            doc_id = UUID(d["id"]) if isinstance(d["id"], str) else d["id"]
            results.append(
                HybridJobItem(
                    id=doc_id,
                    title=d.get("title", "Untitled"),
                    company_name=d.get("company_name", "Unknown"),
                    location=d.get("location", "Remote"),
                    experience_level=d.get("experience_level", "Middle"),
                    employment_type=d.get("employment_type", "Full-time"),
                    min_salary=d.get("min_salary"),
                    max_salary=d.get("max_salary"),
                    currency=d.get("currency", "USD"),
                    is_remote=bool(d.get("is_remote", False)),
                    skills=d.get("skills", []),
                    bm25_rank=item["bm25_rank"],
                    dense_rank=item["dense_rank"],
                    bm25_score=item["bm25_score"],
                    semantic_similarity=item["semantic_similarity"],
                    rrf_score=item["rrf_score"],
                )
            )

        final_response = HybridSearchResponse(
            status="success",
            query=request.query,
            total_candidates=len(candidate_docs),
            count=len(results),
            results=results,
        )

        # --- Cache Set in Redis ---
        if self.cache_service and cache_key:
            self.cache_service.set(cache_key, final_response.model_dump(), ttl=300)

        return final_response, "MISS"
