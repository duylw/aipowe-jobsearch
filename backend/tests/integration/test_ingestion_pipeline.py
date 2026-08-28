import sys
import os
from datetime import datetime, timezone
import pytest

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.services.ingestion_service import IngestionService
from app.core.mongo import get_mongo_db
from app.core.database import SessionLocal
from app.core.solr import get_solr_client
from app.models.job import JobListing


def test_ingestion_pipeline_end_to_end():
    """Verify raw document in MongoDB is ingested into PostgreSQL and Apache Solr."""
    mongo_db = get_mongo_db()
    solr = get_solr_client()

    unique_title = f"Staff Ingestion Engineer (Solr & Kafka) - {datetime.now().timestamp()}"

    # 1. Insert raw scraped payload into MongoDB
    raw_payload = {
        "source_platform": "vietnamworks",
        "external_id": "test_scrape_1001",
        "raw_json": {
            "title": unique_title,
            "company": "ZIGExN Technology Hub",
            "company_website": "https://zigexn.vn",
            "category": "Software Engineering",
            "skills": ["Python", "Apache Solr", "PostgreSQL", "Redis", "Docker"],
            "description": "Building high-scale automated ingestion pipelines with sub-25ms search.",
            "requirements": "Proficiency in asynchronous pipelines and distributed search.",
            "salary_range": "$3000 - $5000 USD",
            "location": "Ho Chi Minh",
            "employment_type": "Full-time",
            "experience_level": "Senior",
            "is_remote": False
        },
        "sync_status": "pending",
        "crawled_at": datetime.now(timezone.utc)
    }
    raw_id = mongo_db.raw_scrapes.insert_one(raw_payload).inserted_id

    # 2. Execute Ingestion Service
    ingestion = IngestionService()
    saved_job = ingestion.process_raw_document(raw_id)
    assert saved_job is not None, "Ingestion must return the persisted JobListing entity"

    # 3. Assert PostgreSQL Persistence
    db = SessionLocal()
    try:
        db_job = db.query(JobListing).filter(JobListing.id == saved_job.id).first()
        assert db_job is not None
        assert db_job.title == unique_title
        assert db_job.min_salary == 3000
        assert db_job.max_salary == 5000
        assert db_job.company.name == "ZIGExN Technology Hub"
        skill_names = [s.name for s in db_job.skills]
        assert "Apache Solr" in skill_names
        assert "Redis" in skill_names
        print(f"\n[Test Result] Ingested job verified in PostgreSQL (ID: {db_job.id})")
    finally:
        db.close()

    # 4. Assert Solr Inverted Index Sync
    solr_query_res = solr.query(q=f'title:"{unique_title}"')
    solr_docs = solr_query_res.get("response", {}).get("docs", [])
    assert len(solr_docs) > 0, "Ingested job must be immediately searchable in Apache Solr"
    print(f"[Test Result] Ingested job verified in Solr Inverted Index (Doc: '{solr_docs[0]['title']}')")

    # 5. Assert MongoDB Status Update
    updated_raw = mongo_db.raw_scrapes.find_one({"_id": raw_id})
    assert updated_raw["sync_status"] == "processed"
    assert "job_id" in updated_raw
    assert updated_raw["job_id"] == str(saved_job.id)
    print(f"[Test Result] MongoDB raw_scrapes status updated to 'processed'")
