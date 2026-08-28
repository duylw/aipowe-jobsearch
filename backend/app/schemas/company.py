from uuid import UUID
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class CompanyBase(BaseModel):
    name: str = Field(..., max_length=255, description="Company name")
    website: Optional[str] = Field(None, max_length=255, description="Company website URL")
    logo_url: Optional[str] = Field(None, max_length=500, description="Company logo URL")
    location: Optional[str] = Field(None, max_length=255, description="Company headquarters location")


class CompanyCreate(CompanyBase):
    pass


class CompanyResponse(CompanyBase):
    id: UUID = Field(..., description="Unique company UUID")
    created_at: datetime = Field(..., description="Creation timestamp")

    model_config = ConfigDict(from_attributes=True)


class CompanyDetailResponse(CompanyResponse):
    active_jobs_count: int = Field(0, description="Number of currently active job postings")
