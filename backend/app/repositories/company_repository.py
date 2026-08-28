from uuid import UUID
from typing import List, Tuple, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.repositories.base import BaseRepository
from app.models.company import Company
from app.models.job import JobListing
from app.schemas.company import CompanyCreate


class CompanyRepository(BaseRepository[Company]):
    """
    PostgreSQL Repository for Company entities.
    """

    def __init__(self, db: Session):
        super().__init__(model=Company, db=db)

    def get_by_slug(self, slug: str) -> Optional[Company]:
        """Fetch company by URL slug."""
        return self.db.query(Company).filter(Company.slug == slug).first()

    def get_paginated(self, page: int = 1, page_size: int = 20) -> Tuple[List[Company], int]:
        """Paginate companies with total count."""
        total = self.db.query(func.count(Company.id)).scalar() or 0
        offset = (page - 1) * page_size
        items = self.db.query(Company).order_by(Company.name.asc()).offset(offset).limit(page_size).all()
        return items, total

    def get_active_jobs_count(self, company_id: UUID) -> int:
        """Count active job listings posted by a company."""
        return (
            self.db.query(func.count(JobListing.id))
            .filter(JobListing.company_id == company_id, JobListing.is_active.is_(True))
            .scalar()
            or 0
        )
