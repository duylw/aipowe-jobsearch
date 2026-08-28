import re
import uuid
from datetime import datetime, timezone
from typing import Optional, Tuple, List, Dict, Any
from bson import ObjectId
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.mongo import get_mongo_db
from app.core.solr import get_solr_client, SolrClient
from app.services.cache_service import CacheService
from app.models.company import Company
from app.models.category import Category
from app.models.skill import Skill
from app.models.job import JobListing


class IngestionService:
    """
    Ingestion & ETL Pipeline Service:
    Extracts raw scraped documents from MongoDB, normalizes entities,
    upserts 3NF records into PostgreSQL, indexes into Apache Solr,
    and invalidates Redis search cache.
    """

    def __init__(
        self,
        db: Optional[Session] = None,
        solr_client: Optional[SolrClient] = None,
        cache_service: Optional[CacheService] = None,
    ):
        self.db = db
        self.solr = solr_client or get_solr_client()
        self.cache = cache_service or CacheService()
        self.mongo = get_mongo_db()

    @staticmethod
    def parse_salary_range(salary_raw: Optional[str]) -> Tuple[Optional[int], Optional[int]]:
        """
        Parses salary string into (min_salary, max_salary) integers in USD.
        Handles: '$2500 - $4000', '2500 - 4000 USD', 'Up to $3500', 'From $1500'.
        """
        if not salary_raw or not isinstance(salary_raw, str):
            return None, None

        clean = salary_raw.replace(",", "").replace("$", "")
        numbers = [int(num) for num in re.findall(r"\b\d+\b", clean)]

        if len(numbers) >= 2:
            return min(numbers[0], numbers[1]), max(numbers[0], numbers[1])
        elif len(numbers) == 1:
            if "up to" in salary_raw.lower() or "max" in salary_raw.lower():
                return None, numbers[0]
            else:
                return numbers[0], None
        return None, None

    def process_raw_document(self, raw_doc_id: Any) -> Optional[JobListing]:
        """
        Processes a single raw scraped document from MongoDB into PostgreSQL and Solr.
        """
        doc_id = ObjectId(raw_doc_id) if isinstance(raw_doc_id, str) else raw_doc_id
        raw_doc = self.mongo.raw_scrapes.find_one({"_id": doc_id})

        if not raw_doc:
            return None

        payload = raw_doc.get("raw_json", {})
        if not payload:
            return None

        should_close_db = False
        db = self.db
        if db is None:
            db = SessionLocal()
            should_close_db = True

        try:
            # 1. Extract & normalize fields
            title = payload.get("title", "Untitled Job").strip()
            description = payload.get("description", "").strip()
            requirements = payload.get("requirements", "").strip()
            location = payload.get("location", "Remote").strip()
            employment_type = payload.get("employment_type", "Full-time")
            experience_level = payload.get("experience_level", "Middle")
            currency = payload.get("currency", "USD")

            min_sal, max_sal = self.parse_salary_range(payload.get("salary_range"))
            if min_sal is None and payload.get("min_salary"):
                min_sal = int(payload["min_salary"])
            if max_sal is None and payload.get("max_salary"):
                max_sal = int(payload["max_salary"])

            is_remote = bool(
                payload.get("is_remote", False)
                or "remote" in location.lower()
                or "remote" in title.lower()
            )

            # 2. Find or create Company
            company_name = payload.get("company", "Independent Employer").strip()
            company = db.query(Company).filter(Company.name == company_name).first()
            if not company:
                company = Company(
                    name=company_name,
                    location=location,
                    website=payload.get("company_website"),
                )
                db.add(company)
                db.commit()
                db.refresh(company)

            # 3. Find or create Category
            category_name = payload.get("category", "Software Engineering").strip()
            category = db.query(Category).filter(Category.name == category_name).first()
            if not category:
                category = db.query(Category).first()
            category_id = category.id if category else 1
            cat_display_name = category.name if category else "Software Engineering"

            # 4. Resolve Skills
            raw_skills = payload.get("skills", [])
            skill_entities: List[Skill] = []
            skill_names: List[str] = []
            for sk_name in raw_skills:
                sk_clean = str(sk_name).strip()
                if not sk_clean:
                    continue
                skill = db.query(Skill).filter(Skill.name == sk_clean).first()
                if not skill:
                    skill = Skill(name=sk_clean, category="General")
                    db.add(skill)
                    db.commit()
                    db.refresh(skill)
                skill_entities.append(skill)
                skill_names.append(sk_clean)

            # 5. Create JobListing in PostgreSQL
            new_job = JobListing(
                company_id=company.id,
                category_id=category_id,
                title=title,
                description=description,
                requirements=requirements,
                location=location,
                employment_type=employment_type,
                experience_level=experience_level,
                min_salary=min_sal,
                max_salary=max_sal,
                currency=currency,
                is_remote=is_remote,
                is_active=True,
                posted_at=datetime.now(timezone.utc),
            )
            new_job.skills = skill_entities
            db.add(new_job)
            db.commit()
            db.refresh(new_job)

            # 6. Index into Apache Solr
            solr_doc = {
                "id": str(new_job.id),
                "company_id": str(company.id),
                "category_id": category_id,
                "category_name": cat_display_name,
                "category_facet": cat_display_name,
                "title": title,
                "description": description,
                "requirements": requirements,
                "company_name": company.name,
                "company_facet": company.name,
                "location": location,
                "location_facet": location,
                "skills": skill_names,
                "skills_facet": skill_names,
                "experience_level": experience_level,
                "employment_type": employment_type,
                "min_salary": min_sal or 0,
                "max_salary": max_sal or 0,
                "currency": currency,
                "is_remote": is_remote,
                "is_active": True,
                "posted_at": new_job.posted_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "created_at": new_job.created_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
            self.solr.add_documents([solr_doc], commit=True)

            # 7. Update MongoDB sync status
            self.mongo.raw_scrapes.update_one(
                {"_id": doc_id},
                {
                    "$set": {
                        "sync_status": "processed",
                        "job_id": str(new_job.id),
                        "processed_at": datetime.now(timezone.utc),
                    }
                },
            )

            # 8. Invalidate Redis search caches
            self.cache.invalidate_patterns(["search:jobs:*", "facets:*"])

            return new_job

        except Exception as e:
            db.rollback()
            self.mongo.raw_scrapes.update_one(
                {"_id": doc_id},
                {
                    "$set": {
                        "sync_status": "failed",
                        "error_message": str(e),
                        "failed_at": datetime.now(timezone.utc),
                    }
                },
            )
            raise e
        finally:
            if should_close_db:
                db.close()

    def process_all_pending(self, limit: int = 100) -> int:
        """
        Scans MongoDB for pending raw records and executes the Ingestion Pipeline.
        """
        pending_cursor = self.mongo.raw_scrapes.find({"sync_status": "pending"}).limit(limit)
        processed_count = 0

        for raw_doc in pending_cursor:
            try:
                self.process_raw_document(raw_doc["_id"])
                processed_count += 1
            except Exception:
                continue

        return processed_count
