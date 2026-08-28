from typing import Generic, TypeVar, List, Optional, Any, Dict
from pydantic import BaseModel, Field

T = TypeVar("T")


class PaginationMeta(BaseModel):
    page: int = Field(1, ge=1, description="Current page number")
    page_size: int = Field(20, ge=1, le=100, description="Items per page")
    total: int = Field(0, ge=0, description="Total number of items matching filter")
    total_pages: int = Field(0, ge=0, description="Total number of pages")
    has_next: bool = Field(False, description="Whether a next page exists")
    has_prev: bool = Field(False, description="Whether a previous page exists")


class PaginatedResponse(BaseModel, Generic[T]):
    status: str = Field("success", description="Response status")
    items: List[T] = Field(default_factory=list, description="List of items on current page")
    pagination: PaginationMeta = Field(..., description="Pagination metadata")
    facets: Optional[Dict[str, Dict[str, int]]] = Field(None, description="Faceted counts if requested")


class BaseResponse(BaseModel, Generic[T]):
    status: str = Field("success", description="Response status")
    data: Optional[T] = Field(None, description="Data payload")
    message: Optional[str] = Field(None, description="Informational message")


class ServiceHealthItem(BaseModel):
    status: str = Field(..., description="Service status: healthy, degraded, or unhealthy")
    latency_ms: Optional[float] = Field(None, description="Response latency in milliseconds")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional metadata or error info")


class HealthCheckResponse(BaseModel):
    status: str = Field(..., description="Overall system health status")
    environment: str = Field(..., description="Application environment")
    timestamp: str = Field(..., description="ISO 8601 timestamp")
    services: Dict[str, ServiceHealthItem] = Field(..., description="Health status per multi-db service")
