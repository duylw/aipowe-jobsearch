from fastapi import APIRouter, Depends, status
from app.schemas.common import HealthCheckResponse
from app.services.health_service import HealthService
from app.core.dependencies import get_health_service

router = APIRouter(prefix="/health", tags=["System Health"])


@router.get(
    "",
    response_model=HealthCheckResponse,
    status_code=status.HTTP_200_OK,
    summary="Multi-DB Infrastructure Health Check",
    description="Probes round-trip connectivity and response latency across PostgreSQL, Apache Solr, MongoDB, and Redis.",
)
def get_health(health_service: HealthService = Depends(get_health_service)) -> HealthCheckResponse:
    return health_service.check_health()
