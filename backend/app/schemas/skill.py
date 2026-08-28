from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class SkillResponse(BaseModel):
    id: int = Field(..., description="Unique skill integer ID")
    name: str = Field(..., description="Skill name")
    category: Optional[str] = Field(None, description="Tech category (e.g. Backend, Cloud)")

    model_config = ConfigDict(from_attributes=True)
