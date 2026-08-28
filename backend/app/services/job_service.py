from uuid import UUID
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any, Tuple

from app.repositories.job_repository import JobRepository
from app.repositories.solr_repository import SolrRepository
from app.services.cache_service import CacheService
from app.schemas.job import (
    JobFilterParams,
    JobCreate,
    JobUpdate,
    JobSummaryResponse,
    JobDetailResponse,
)
from app.schemas.common import PaginatedResponse, PaginationMeta
from app.schemas.facet import SearchFacetResponse
from app.core.exceptions import EntityNotFoundError


class JobService:
    """
    Business Logic Service for Job Listings, integrating Redis Cache-Aside,
    Solr eDisMax search routing, PostgreSQL fallback, and Cache Invalidation.
    """

    def __init__(
        self,
        job_repository: JobRepository,
        solr_repository: Optional[SolrRepository] = None,
        cache_service: Optional[CacheService] = None,
    ):
        self.job_repo = job_repository
        self.solr_repo = solr_repository
        self.cache_service = cache_service

    def get_job_detail(self, job_id: UUID) -> Tuple[JobDetailResponse, str]:
        """
        Fetch full job details with Redis Cache-Aside.
        Returns a tuple of (JobDetailResponse, "HIT" | "MISS").
        """
        cache_key = self.cache_service.generate_job_detail_key(job_id) if self.cache_service else None

        if self.cache_service and cache_key:
            cached_val = self.cache_service.get(cache_key)
            if cached_val:
                return JobDetailResponse.model_validate(cached_val), "HIT"

        job = self.job_repo.get_by_id_with_relations(job_id)
        if not job:
            raise EntityNotFoundError(entity_name="JobListing", entity_id=job_id)

        response_dto = JobDetailResponse.model_validate(job)

        if self.cache_service and cache_key:
            self.cache_service.set(cache_key, response_dto.model_dump(), ttl=300)

        return response_dto, "MISS"

    def list_jobs(self, params: JobFilterParams) -> Tuple[PaginatedResponse[JobSummaryResponse], str]:
        """
        Search and filter jobs with Redis Cache-Aside.
        Returns a tuple of (PaginatedResponse, "HIT" | "MISS").
        """
        cache_key = (
            self.cache_service.generate_search_key(params.model_dump())
            if self.cache_service
            else None
        )

        if self.cache_service and cache_key:
            cached_data = self.cache_service.get(cache_key)
            if cached_data:
                return PaginatedResponse[JobSummaryResponse].model_validate(cached_data), "HIT"

        # If query is provided and Solr is available, use Solr Inverted Index
        if self.solr_repo and (params.query or params.include_facets):
            try:
                solr_filters: Dict[str, Any] = {}
                if params.location:
                    solr_filters["location"] = params.location
                if params.skills:
                    solr_filters["skills"] = params.skills
                if params.experience_level:
                    solr_filters["experience_level"] = params.experience_level
                if params.category:
                    solr_filters["category"] = params.category
                if params.is_remote is not None:
                    solr_filters["is_remote"] = params.is_remote
                if params.min_salary is not None:
                    solr_filters["min_salary"] = params.min_salary
                if params.max_salary is not None:
                    solr_filters["max_salary"] = params.max_salary

                sort_map = {
                    "salary_desc": "max_salary desc, posted_at desc",
                    "salary_asc": "min_salary asc, posted_at desc",
                    "posted_at_desc": "posted_at desc, id desc",
                    "relevance": "score desc, posted_at desc",
                }
                solr_sort = sort_map.get(params.sort_by or "", "score desc, posted_at desc")

                solr_res = self.solr_repo.search_jobs(
                    query=params.query,
                    filters=solr_filters,
                    sort=solr_sort,
                    page=params.page,
                    page_size=params.page_size,
                    include_facets=params.include_facets,
                )

                total = solr_res["total"]
                total_pages = solr_res["total_pages"]

                items: List[JobSummaryResponse] = []
                for d in solr_res["docs"]:
                    posted_dt = (
                        datetime.fromisoformat(d["posted_at"].replace("Z", "+00:00"))
                        if isinstance(d.get("posted_at"), str)
                        else (d.get("posted_at") or datetime.now(timezone.utc))
                    )
                    items.append(
                        JobSummaryResponse(
                            id=UUID(d["id"]) if isinstance(d["id"], str) else d["id"],
                            title=d.get("title", ""),
                            company_name=d.get("company_name", "Unknown"),
                            company_logo=None,
                            category_name=d.get("category_name"),
                            location=d.get("location", ""),
                            employment_type=d.get("employment_type", "Full-time"),
                            experience_level=d.get("experience_level", "Middle"),
                            min_salary=d.get("min_salary"),
                            max_salary=d.get("max_salary"),
                            currency=d.get("currency", "USD"),
                            is_remote=bool(d.get("is_remote", False)),
                            skills=d.get("skills", []),
                            posted_at=posted_dt,
                            score=d.get("score"),
                        )
                    )

                result_response = PaginatedResponse(
                    status="success",
                    items=items,
                    pagination=PaginationMeta(
                        page=params.page,
                        page_size=params.page_size,
                        total=total,
                        total_pages=total_pages,
                        has_next=params.page < total_pages,
                        has_prev=params.page > 1,
                    ),
                    facets=solr_res.get("facets"),
                )

                if self.cache_service and cache_key:
                    self.cache_service.set(cache_key, result_response.model_dump(), ttl=300)

                return result_response, "MISS"
            except Exception:
                # Fallback to PostgreSQL on search engine failure
                pass

        # PostgreSQL Fallback Query
        db_items, total = self.job_repo.get_paginated(params)
        total_pages = (total + params.page_size - 1) // params.page_size if total > 0 else 0

        items = [
            JobSummaryResponse(
                id=job.id,
                title=job.title,
                company_name=job.company.name if job.company else "Unknown",
                company_logo=job.company.logo_url if job.company else None,
                category_name=job.category.name if job.category else None,
                location=job.location,
                employment_type=job.employment_type,
                experience_level=job.experience_level,
                min_salary=job.min_salary,
                max_salary=job.max_salary,
                currency=job.currency,
                is_remote=job.is_remote,
                skills=[s.name for s in job.skills],
                posted_at=job.posted_at,
            )
            for job in db_items
        ]

        result_response = PaginatedResponse(
            status="success",
            items=items,
            pagination=PaginationMeta(
                page=params.page,
                page_size=params.page_size,
                total=total,
                total_pages=total_pages,
                has_next=params.page < total_pages,
                has_prev=params.page > 1,
            ),
        )

        if self.cache_service and cache_key:
            self.cache_service.set(cache_key, result_response.model_dump(), ttl=300)

        return result_response, "MISS"

    def create_job(self, job_in: JobCreate) -> JobDetailResponse:
        """
        Creates a new job in PostgreSQL, synchronizes to Solr Core,
        and invalidates Redis cache keys.
        """
        job = self.job_repo.create_job(job_in)

        # Synchronize new record to Solr if available
        if self.solr_repo and hasattr(self.solr_repo.client, "add_documents"):
            try:
                doc = {
                    "id": str(job.id),
                    "company_id": str(job.company_id),
                    "category_id": job.category_id,
                    "category_name": job.category.name if job.category else None,
                    "category_facet": job.category.name if job.category else None,
                    "title": job.title,
                    "description": job.description,
                    "requirements": job.requirements or "",
                    "company_name": job.company.name if job.company else "Unknown",
                    "company_facet": job.company.name if job.company else "Unknown",
                    "location": job.location,
                    "location_facet": job.location,
                    "skills": [s.name for s in job.skills],
                    "skills_facet": [s.name for s in job.skills],
                    "experience_level": job.experience_level,
                    "employment_type": job.employment_type,
                    "min_salary": job.min_salary or 0,
                    "max_salary": job.max_salary or 0,
                    "currency": job.currency,
                    "is_remote": job.is_remote,
                    "is_active": job.is_active,
                    "posted_at": job.posted_at.strftime("%Y-%m-%dT%H:%M:%SZ") if job.posted_at else None,
                    "created_at": job.created_at.strftime("%Y-%m-%dT%H:%M:%SZ") if job.created_at else None,
                }
                self.solr_repo.client.add_documents([doc], commit=True)
            except Exception:
                pass

        # Invalidate Cache
        if self.cache_service:
            self.cache_service.invalidate_patterns(["search:jobs:*", "facets:*"])

        return JobDetailResponse.model_validate(job)

    def get_search_facets(self) -> SearchFacetResponse:
        """
        Fetch active facet aggregation counts from Redis cache or Solr.
        """
        cache_key = self.cache_service.generate_facets_key() if self.cache_service else None
        if self.cache_service and cache_key:
            cached = self.cache_service.get(cache_key)
            if cached:
                return SearchFacetResponse.model_validate(cached)

        if not self.solr_repo:
            return SearchFacetResponse()

        raw_facets = self.solr_repo.get_faceted_aggregation(
            ["location_facet", "skills_facet", "experience_level", "category_facet"]
        )
        response_dto = SearchFacetResponse(
            locations=raw_facets.get("location_facet", {}),
            skills=raw_facets.get("skills_facet", {}),
            experience_levels=raw_facets.get("experience_level", {}),
            categories=raw_facets.get("category_facet", {}),
        )

        if self.cache_service and cache_key:
            self.cache_service.set(cache_key, response_dto.model_dump(), ttl=300)

        return response_dto

    def get_suggestions(self, prefix: str, limit: int = 5) -> List[str]:
        """
        Prefix auto-complete suggestions.
        """
        if not self.solr_repo or not prefix:
            return []
        return self.solr_repo.get_suggestions(prefix=prefix, limit=limit)
