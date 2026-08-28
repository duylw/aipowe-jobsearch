from uuid import UUID
from typing import List, Optional
from pydantic import BaseModel, Field


class HybridSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Natural language search query or candidate profile snippet")
    top_k: int = Field(10, ge=1, le=50, description="Number of hybrid-ranked results to return")
    candidate_limit: int = Field(100, ge=10, le=200, description="Number of initial candidates retrieved via BM25")
    location: Optional[str] = Field(None, description="Optional location filter")
    category: Optional[str] = Field(None, description="Optional category filter")
    is_remote: Optional[bool] = Field(None, description="Optional remote filter")
    min_salary: Optional[int] = Field(None, ge=0, description="Minimum expected salary")
    max_salary: Optional[int] = Field(None, ge=0, description="Maximum expected salary")
    rrf_k: int = Field(60, ge=1, le=100, description="Reciprocal Rank Fusion smoothing constant k (default 60)")


class HybridJobItem(BaseModel):
    id: UUID
    title: str
    company_name: str
    location: str
    experience_level: str = "Middle"
    employment_type: str = "Full-time"
    min_salary: Optional[int] = None
    max_salary: Optional[int] = None
    currency: str = "USD"
    is_remote: bool = False
    skills: List[str] = Field(default_factory=list)
    bm25_rank: Optional[int] = Field(None, description="Rank position in Solr BM25 list (1-indexed)")
    dense_rank: Optional[int] = Field(None, description="Rank position in Dense Vector list (1-indexed)")
    bm25_score: Optional[float] = Field(None, description="Raw Solr BM25 relevance score")
    semantic_similarity: Optional[float] = Field(None, description="Dense Cosine Similarity score [-1.0, 1.0]")
    rrf_score: float = Field(..., description="Reciprocal Rank Fusion fused score")


class HybridSearchResponse(BaseModel):
    status: str = "success"
    query: str
    total_candidates: int
    count: int
    results: List[HybridJobItem]
