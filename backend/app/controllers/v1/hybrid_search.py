from fastapi import APIRouter, Depends, status

from app.schemas.hybrid_search import HybridSearchRequest, HybridSearchResponse
from app.services.hybrid_search_service import HybridSearchService
from app.core.dependencies import get_hybrid_search_service

router = APIRouter(prefix="/jobs", tags=["AI Hybrid Search"])


@router.post(
    "/hybrid-search",
    response_model=HybridSearchResponse,
    status_code=status.HTTP_200_OK,
    summary="AI Hybrid Search (BM25 + Dense Vector RRF)",
    description="Executes two-stage hybrid retrieval: Solr BM25 candidate filtering, Dense Vector semantic re-ranking, and Reciprocal Rank Fusion (k=60).",
)
def hybrid_search_jobs(
    payload: HybridSearchRequest,
    service: HybridSearchService = Depends(get_hybrid_search_service),
) -> HybridSearchResponse:
    return service.search_hybrid(payload)
