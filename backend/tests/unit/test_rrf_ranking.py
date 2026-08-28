import pytest
from app.services.hybrid_search_service import HybridSearchService


def test_rrf_scoring_math_and_fusion_order():
    """
    Verify mathematical correctness of Reciprocal Rank Fusion (k=60):
    RRF(d) = sum(1 / (k + rank))
    """
    # Candidate lists with simulated scores
    bm25_docs = [
        {"id": "doc_A", "score": 15.2, "title": "Job A"},
        {"id": "doc_B", "score": 12.1, "title": "Job B"},
        {"id": "doc_C", "score": 8.5, "title": "Job C"},
    ]

    dense_docs = [
        {"id": "doc_B", "semantic_similarity": 0.95, "title": "Job B"},
        {"id": "doc_D", "semantic_similarity": 0.88, "title": "Job D"},
        {"id": "doc_A", "semantic_similarity": 0.72, "title": "Job A"},
    ]

    fused = HybridSearchService.calculate_rrf_scores(
        bm25_ranked_docs=bm25_docs,
        dense_ranked_docs=dense_docs,
        k=60
    )

    # doc_B: Rank 2 in BM25, Rank 1 in Dense -> RRF = 1/62 + 1/61 = 0.016129 + 0.016393 = 0.032522
    # doc_A: Rank 1 in BM25, Rank 3 in Dense -> RRF = 1/61 + 1/63 = 0.016393 + 0.015873 = 0.032266
    # doc_D: None in BM25, Rank 2 in Dense -> RRF = 1/62 = 0.016129
    # doc_C: Rank 3 in BM25, None in Dense -> RRF = 1/63 = 0.015873

    assert len(fused) == 4
    assert fused[0]["doc"]["id"] == "doc_B", "doc_B must be Rank 1 because it scored high in both lists"
    assert fused[1]["doc"]["id"] == "doc_A", "doc_A must be Rank 2"
    assert fused[2]["doc"]["id"] == "doc_D", "doc_D must be Rank 3"
    assert fused[3]["doc"]["id"] == "doc_C", "doc_C must be Rank 4"

    # Validate detailed score tracking
    assert fused[0]["bm25_rank"] == 2
    assert fused[0]["dense_rank"] == 1
    assert pytest.approx(fused[0]["rrf_score"], rel=1e-3) == 0.032522


def test_rrf_single_source_fallback():
    """Verify RRF handles candidates that only appear in one of the sources."""
    bm25_only = [{"id": "doc_solo", "score": 10.0}]
    dense_empty = []

    fused = HybridSearchService.calculate_rrf_scores(bm25_only, dense_empty, k=60)
    assert len(fused) == 1
    assert fused[0]["doc"]["id"] == "doc_solo"
    assert fused[0]["bm25_rank"] == 1
    assert fused[0]["dense_rank"] is None
    assert pytest.approx(fused[0]["rrf_score"], rel=1e-3) == 1.0 / 61.0
