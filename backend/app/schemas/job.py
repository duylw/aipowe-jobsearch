from uuid import UUID
from datetime import datetime
from typing import List, Optional, Any
from pydantic import BaseModel, Field, ConfigDict

from app.schemas.company import CompanyResponse
from app.schemas.category import CategoryResponse
from app.schemas.skill import SkillResponse


class JobFilterParams(BaseModel):
    query: Optional[str] = Field(None, description="Full-text search keyword")
    location: Optional[str] = Field(None, description="Filter by location (e.g. Ho Chi Minh, Tokyo)")
    skills: Optional[List[str]] = Field(None, description="Filter by skill names")
    experience_level: Optional[str] = Field(None, description="Filter by level: Junior, Middle, Senior, Lead")
    category: Optional[str] = Field(None, description="Filter by category name")
    is_remote: Optional[bool] = Field(None, description="Filter remote positions only")
    min_salary: Optional[int] = Field(None, ge=0, description="Minimum expected salary")
    max_salary: Optional[int] = Field(None, ge=0, description="Maximum expected salary")
    sort_by: Optional[str] = Field("posted_at_desc", description="Sorting: posted_at_desc, salary_desc, relevance")
    page: int = Field(1, ge=1, description="Page number (1-indexed)")
    page_size: int = Field(20, ge=1, le=100, description="Page size (max 100)")
    include_facets: bool = Field(True, description="Whether to include faceted counts")


class JobCreate(BaseModel):
    company_id: UUID = Field(..., description="Company UUID")
    category_id: int = Field(..., description="Category ID")
    title: str = Field(..., max_length=255, description="Job title")
    description: str = Field(..., description="Detailed job description")
    requirements: Optional[str] = Field(None, description="Job requirements and candidate profile")
    location: str = Field(..., max_length=255, description="Job location")
    employment_type: str = Field("Full-time", max_length=50, description="Full-time, Part-time, Contract")
    experience_level: str = Field("Middle", max_length=50, description="Junior, Middle, Senior, Lead")
    min_salary: Optional[int] = Field(None, ge=0, description="Minimum salary in USD")
    max_salary: Optional[int] = Field(None, ge=0, description="Maximum salary in USD")
    currency: str = Field("USD", max_length=10, description="Currency code")
    is_remote: bool = Field(False, description="Is remote position")
    is_active: bool = Field(True, description="Is listing active")
    skill_ids: Optional[List[int]] = Field(default_factory=list, description="Associated skill integer IDs")


class JobUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = Field(None)
    requirements: Optional[str] = Field(None)
    location: Optional[str] = Field(None, max_length=255)
    employment_type: Optional[str] = Field(None, max_length=50)
    experience_level: Optional[str] = Field(None, max_length=50)
    min_salary: Optional[int] = Field(None, ge=0)
    max_salary: Optional[int] = Field(None, ge=0)
    is_remote: Optional[bool] = Field(None)
    is_active: Optional[bool] = Field(None)
    skill_ids: Optional[List[int]] = Field(None)


class JobSummaryResponse(BaseModel):
    id: UUID = Field(..., description="Job UUID")
    title: str = Field(..., description="Job title")
    company_name: str = Field(..., description="Company name")
    company_logo: Optional[str] = Field(None, description="Company logo URL")
    category_name: Optional[str] = Field(None, description="Category name")
    location: str = Field(..., description="Job location")
    employment_type: str = Field(..., description="Employment type")
    experience_level: str = Field(..., description="Experience level")
    min_salary: Optional[int] = Field(None, description="Min salary (USD)")
    max_salary: Optional[int] = Field(None, description="Max salary (USD)")
    currency: str = Field("USD", description="Currency")
    is_remote: bool = Field(..., description="Remote flag")
    skills: List[str] = Field(default_factory=list, description="List of tech skills")
    posted_at: datetime = Field(..., description="Posted timestamp")
    score: Optional[float] = Field(None, description="Search relevance score if applicable")

    model_config = ConfigDict(from_attributes=True)


class JobDetailResponse(BaseModel):
    id: UUID = Field(..., description="Job UUID")
    title: str = Field(..., description="Job title")
    description: str = Field(..., description="Full description")
    requirements: Optional[str] = Field(None, description="Requirements")
    location: str = Field(..., description="Location")
    employment_type: str = Field(..., description="Employment type")
    experience_level: str = Field(..., description="Experience level")
    min_salary: Optional[int] = Field(None, description="Min salary")
    max_salary: Optional[int] = Field(None, description="Max salary")
    currency: str = Field("USD", description="Currency")
    is_remote: bool = Field(..., description="Remote flag")
    is_active: bool = Field(..., description="Active status")
    posted_at: datetime = Field(..., description="Posted timestamp")
    created_at: datetime = Field(..., description="Creation timestamp")
    company: CompanyResponse = Field(..., description="Full company details")
    category: Optional[CategoryResponse] = Field(None, description="Category details")
    skills: List[SkillResponse] = Field(default_factory=list, description="Skill entities")

    model_config = ConfigDict(from_attributes=True)
