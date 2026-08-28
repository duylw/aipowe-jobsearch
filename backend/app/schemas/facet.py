from typing import Dict, List, Any
from pydantic import BaseModel, Field


class FacetItem(BaseModel):
    name: str = Field(..., description="Facet bucket name")
    count: int = Field(..., description="Number of matching jobs")


class FacetGroupResponse(BaseModel):
    field_name: str = Field(..., description="Field identifier")
    buckets: List[FacetItem] = Field(default_factory=list, description="Aggregated buckets")


class SearchFacetResponse(BaseModel):
    locations: Dict[str, int] = Field(default_factory=dict, description="Location facet counts")
    skills: Dict[str, int] = Field(default_factory=dict, description="Top skills facet counts")
    experience_levels: Dict[str, int] = Field(default_factory=dict, description="Experience level facet counts")
    categories: Dict[str, int] = Field(default_factory=dict, description="Category facet counts")
