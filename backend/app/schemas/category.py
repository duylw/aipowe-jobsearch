from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class CategoryResponse(BaseModel):
    id: int = Field(..., description="Category ID")
    name: str = Field(..., description="Category name")
    slug: str = Field(..., description="URL slug")
    description: Optional[str] = Field(None, description="Category description")

    model_config = ConfigDict(from_attributes=True)
