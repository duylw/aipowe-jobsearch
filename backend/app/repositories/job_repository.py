from uuid import UUID
from typing import List, Tuple, Optional, Any
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import func, desc, asc

from app.repositories.base import BaseRepository
from app.models.job import JobListing
from app.models.skill import Skill
from app.schemas.job import JobFilterParams, JobCreate, JobUpdate


class JobRepository(BaseRepository[JobListing]):
    """
    Specialized PostgreSQL Repository for JobListing entities,
    leveraging 3NF relations and B-Tree compound indexes.
    """

    def __init__(self, db: Session):
        super().__init__(model=JobListing, db=db)

    def get_by_id_with_relations(self, job_id: UUID) -> Optional[JobListing]:
        """
        Fetch a job by UUID with eager-loaded relations (Company, Category, Skills).
        """
        return (
            self.db.query(JobListing)
            .options(
                joinedload(JobListing.company),
                joinedload(JobListing.category),
                selectinload(JobListing.skills)
            )
            .filter(JobListing.id == job_id)
            .first()
        )

    def get_paginated(self, params: JobFilterParams) -> Tuple[List[JobListing], int]:
        """
        Executes an optimized SQLAlchemy query utilizing composite B-Tree indexes.
        Returns a tuple of (items, total_count).
        """
        query = (
            self.db.query(JobListing)
            .options(
                joinedload(JobListing.company),
                joinedload(JobListing.category),
                selectinload(JobListing.skills)
            )
            .filter(JobListing.is_active.is_(True))
        )

        # 1. Location filter (utilizes idx_jobs_location)
        if params.location:
            if "," in params.location:
                locs = [x.strip() for x in params.location.split(",") if x.strip()]
                query = query.filter(JobListing.location.in_(locs))
            else:
                query = query.filter(JobListing.location == params.location)

        # 2. Experience level filter (utilizes idx_jobs_experience)
        if params.experience_level:
            if "," in params.experience_level:
                exps = [x.strip() for x in params.experience_level.split(",") if x.strip()]
                query = query.filter(JobListing.experience_level.in_(exps))
            else:
                query = query.filter(JobListing.experience_level == params.experience_level)

        # 3. Category filter (utilizes idx_jobs_category_active)
        if params.category:
            if "," in params.category:
                from app.models.category import Category
                cats = [x.strip() for x in params.category.split(",") if x.strip()]
                query = query.filter(JobListing.category.has(Category.name.in_(cats)))
            else:
                query = query.filter(JobListing.category.has(name=params.category))

        # 4. Remote filter
        if params.is_remote is not None:
            query = query.filter(JobListing.is_remote.is_(params.is_remote))

        # 5. Salary range filter (utilizes idx_jobs_salary)
        if params.min_salary is not None:
            query = query.filter(JobListing.max_salary >= params.min_salary)
        if params.max_salary is not None:
            query = query.filter(JobListing.min_salary <= params.max_salary)

        # 6. Skills filter
        if params.skills:
            for skill_name in params.skills:
                query = query.filter(JobListing.skills.any(Skill.name == skill_name))

        # Total count
        total = query.with_entities(func.count(JobListing.id)).scalar() or 0

        # 7. Sorting
        if params.sort_by == "salary_desc":
            query = query.order_by(desc(JobListing.max_salary), desc(JobListing.posted_at))
        elif params.sort_by == "salary_asc":
            query = query.order_by(asc(JobListing.min_salary), desc(JobListing.posted_at))
        else:
            # Default: posted_at_desc (utilizes idx_jobs_posted_at)
            query = query.order_by(desc(JobListing.posted_at), desc(JobListing.id))

        # 8. Pagination
        offset = (params.page - 1) * params.page_size
        items = query.offset(offset).limit(params.page_size).all()

        return items, total

    def create_job(self, job_in: JobCreate) -> JobListing:
        """
        Creates a new job listing and links associated skill entities.
        """
        job_data = job_in.model_dump(exclude={"skill_ids"})
        new_job = JobListing(**job_data)

        if job_in.skill_ids:
            skills = self.db.query(Skill).filter(Skill.id.in_(job_in.skill_ids)).all()
            new_job.skills = skills

        self.db.add(new_job)
        self.db.commit()
        self.db.refresh(new_job)
        return self.get_by_id_with_relations(new_job.id) or new_job
