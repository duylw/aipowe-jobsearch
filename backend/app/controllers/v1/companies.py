from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from app.schemas.company import CompanyResponse, CompanyDetailResponse
from app.schemas.common import PaginatedResponse
from app.services.company_service import CompanyService
from app.core.dependencies import get_company_service

router = APIRouter(prefix="/companies", tags=["Companies"])


@router.get(
    "",
    response_model=PaginatedResponse[CompanyResponse],
    status_code=status.HTTP_200_OK,
    summary="List Companies",
    description="Returns a paginated list of registered tech companies.",
)
def list_companies(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Page size"),
    service: CompanyService = Depends(get_company_service),
) -> PaginatedResponse[CompanyResponse]:
    return service.list_companies(page=page, page_size=page_size)


@router.get(
    "/{company_id}",
    response_model=CompanyDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Company Details",
    description="Fetches company profile along with active job count.",
)
def get_company_detail(
    company_id: UUID,
    service: CompanyService = Depends(get_company_service),
) -> CompanyDetailResponse:
    return service.get_company_detail(company_id=company_id)
