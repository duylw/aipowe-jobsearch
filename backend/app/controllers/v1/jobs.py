from uuid import UUID
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, Response, status

from app.schemas.job import (
    JobFilterParams,
    JobCreate,
    JobSummaryResponse,
    JobDetailResponse,
)
from app.schemas.common import PaginatedResponse
from app.schemas.facet import SearchFacetResponse
from app.services.job_service import JobService
from app.core.dependencies import get_job_service

router = APIRouter(prefix="/jobs", tags=["Job Listings"])


@router.get(
    "",
    response_model=PaginatedResponse[JobSummaryResponse],
    status_code=status.HTTP_200_OK,
    summary="Search and Filter Job Listings",
    description="Full-text keyword search via Apache Solr eDisMax with faceted filtering, or PostgreSQL fallback, backed by Redis Cache-Aside.",
)
def list_jobs(
    response: Response,
    query: Optional[str] = Query(None, description="Search keyword (title, skills, description)"),
    location: Optional[str] = Query(None, description="Location name"),
    skills: Optional[List[str]] = Query(None, description="Skill filters"),
    experience_level: Optional[str] = Query(None, description="Junior, Middle, Senior, Lead"),
    category: Optional[str] = Query(None, description="Category name"),
    is_remote: Optional[bool] = Query(None, description="Remote positions flag"),
    min_salary: Optional[int] = Query(None, ge=0, description="Minimum expected salary (USD)"),
    max_salary: Optional[int] = Query(None, ge=0, description="Maximum expected salary (USD)"),
    sort_by: Optional[str] = Query("posted_at_desc", description="posted_at_desc, salary_desc, salary_asc, relevance"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Page size"),
    include_facets: bool = Query(True, description="Include faceted counts"),
    service: JobService = Depends(get_job_service),
) -> PaginatedResponse[JobSummaryResponse]:
    params = JobFilterParams(
        query=query,
        location=location,
        skills=skills,
        experience_level=experience_level,
        category=category,
        is_remote=is_remote,
        min_salary=min_salary,
        max_salary=max_salary,
        sort_by=sort_by,
        page=page,
        page_size=page_size,
        include_facets=include_facets,
    )
    result, cache_status = service.list_jobs(params)
    response.headers["X-Cache-Status"] = cache_status
    return result


@router.get(
    "/facets",
    response_model=SearchFacetResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Aggregated Search Facets",
    description="Returns dynamic facet counts grouped by locations, tech skills, categories, and experience levels.",
)
def get_facets(service: JobService = Depends(get_job_service)) -> SearchFacetResponse:
    return service.get_search_facets()


@router.get(
    "/suggestions",
    response_model=List[str],
    status_code=status.HTTP_200_OK,
    summary="Search Auto-Complete Suggestions",
    description="Provides fast title suggestions matching a search prefix.",
)
def get_suggestions(
    prefix: str = Query(..., min_length=1, description="Prefix to auto-complete"),
    limit: int = Query(5, ge=1, le=20, description="Max suggestions to return"),
    service: JobService = Depends(get_job_service),
) -> List[str]:
    return service.get_suggestions(prefix=prefix, limit=limit)


@router.get(
    "/{job_id}",
    response_model=JobDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Job Listing Details",
    description="Fetches full 3NF details of a specific job listing including company info and required skills.",
)
def get_job_detail(
    job_id: UUID,
    response: Response,
    service: JobService = Depends(get_job_service),
) -> JobDetailResponse:
    job, cache_status = service.get_job_detail(job_id=job_id)
    response.headers["X-Cache-Status"] = cache_status
    return job


@router.post(
    "",
    response_model=JobDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create New Job Listing",
    description="Persists a new job listing to PostgreSQL, syncs immediately into Apache Solr, and invalidates Redis cache.",
)
def create_job(
    payload: JobCreate,
    service: JobService = Depends(get_job_service),
) -> JobDetailResponse:
    return service.create_job(job_in=payload)
