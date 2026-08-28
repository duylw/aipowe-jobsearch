from uuid import UUID
from typing import List
from app.repositories.company_repository import CompanyRepository
from app.schemas.company import CompanyResponse, CompanyDetailResponse, CompanyCreate
from app.schemas.common import PaginatedResponse, PaginationMeta
from app.core.exceptions import EntityNotFoundError


class CompanyService:
    """
    Business Logic Service for Companies.
    """

    def __init__(self, company_repository: CompanyRepository):
        self.company_repo = company_repository

    def get_company_detail(self, company_id: UUID) -> CompanyDetailResponse:
        company = self.company_repo.get_by_id(company_id)
        if not company:
            raise EntityNotFoundError(entity_name="Company", entity_id=company_id)
        active_jobs = self.company_repo.get_active_jobs_count(company.id)
        return CompanyDetailResponse(
            id=company.id,
            name=company.name,
            website=company.website,
            logo_url=company.logo_url,
            location=company.location,
            created_at=company.created_at,
            active_jobs_count=active_jobs,
        )

    def list_companies(self, page: int = 1, page_size: int = 20) -> PaginatedResponse[CompanyResponse]:
        items, total = self.company_repo.get_paginated(page=page, page_size=page_size)
        total_pages = (total + page_size - 1) // page_size if total > 0 else 0
        return PaginatedResponse(
            status="success",
            items=[CompanyResponse.model_validate(c) for c in items],
            pagination=PaginationMeta(
                page=page,
                page_size=page_size,
                total=total,
                total_pages=total_pages,
                has_next=page < total_pages,
                has_prev=page > 1,
            ),
        )
