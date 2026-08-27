import uuid
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.skill import job_skills


class JobListing(Base):
    __tablename__ = "job_listings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True)
    
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=False)
    requirements = Column(Text, nullable=True)
    
    min_salary = Column(Integer, nullable=True)
    max_salary = Column(Integer, nullable=True)
    currency = Column(String(10), default="USD", nullable=False)
    
    location = Column(String(255), nullable=False)
    employment_type = Column(String(50), default="Full-time", nullable=False)  # Full-time, Part-time, Contract
    experience_level = Column(String(50), default="Mid-Level", nullable=False)  # Junior, Mid-Level, Senior, Lead, Architect
    
    is_remote = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    posted_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    company = relationship("Company", back_populates="jobs")
    category = relationship("Category", back_populates="jobs")
    skills = relationship("Skill", secondary=job_skills, backref="jobs")

    # B-Tree & Composite Indexes for high-performance faceted querying
    __table_args__ = (
        Index("idx_jobs_salary", "min_salary", "max_salary"),
        Index("idx_jobs_posted_at", posted_at.desc()),
        Index("idx_jobs_location", "location"),
        Index("idx_jobs_experience", "experience_level"),
        Index("idx_jobs_category_active", "category_id", "is_active"),
        Index("idx_jobs_remote_active", "is_remote", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<JobListing(id={self.id}, title='{self.title}', company_id={self.company_id})>"
