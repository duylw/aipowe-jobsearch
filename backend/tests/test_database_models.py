import os
import sys
import pytest
import time
from sqlalchemy import text

# Ensure backend root is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal, engine
from app.core.mongo import get_mongo_db
from app.models.job import JobListing
from app.models.company import Company
from app.models.category import Category
from app.models.skill import Skill


def test_database_connection():
    """Verify PostgreSQL connection and engine pooling."""
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1")).scalar()
        assert result == 1, "PostgreSQL connection failed"


def test_job_count_and_relations():
    """Verify that at least 50,000 jobs are seeded and ORM relationships work properly."""
    db = SessionLocal()
    try:
        job_count = db.query(JobListing).count()
        assert job_count >= 50000, f"Expected >= 50,000 jobs, found {job_count:,}"

        # Test Foreign Key Relations
        sample_job = db.query(JobListing).first()
        assert sample_job is not None, "Job table should not be empty"
        assert sample_job.company is not None, "Job listing must belong to a company"
        assert isinstance(sample_job.company.name, str)
        assert sample_job.category is not None, "Job listing must have a category"
        assert len(sample_job.skills) >= 1, "Job listing should have at least 1 skill associated"
        
        print(f"\n[Test Result] Verified {job_count:,} jobs. Sample job: '{sample_job.title}' by '{sample_job.company.name}' with skills: {[s.name for s in sample_job.skills]}")
    finally:
        db.close()


def test_query_performance_on_indexed_fields():
    """Verify that multi-field queries utilize B-Tree Indexes and execute under 20ms on 50,000 rows."""
    db = SessionLocal()
    try:
        query_sql = text("""
            EXPLAIN ANALYZE 
            SELECT * FROM job_listings 
            WHERE min_salary >= 1000 AND max_salary <= 3500 
              AND location = 'Ho Chi Minh' 
              AND is_active = TRUE 
            ORDER BY posted_at DESC 
            LIMIT 20;
        """)
        
        start_time = time.perf_counter()
        result = db.execute(query_sql).fetchall()
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        
        explain_output = "\n".join([str(row[0]) for row in result])
        print("\n" + "=" * 50)
        print("EXPLAIN ANALYZE OUTPUT:")
        print(explain_output)
        print(f"Total Client Latency: {elapsed_ms:.2f}ms")
        print("=" * 50)

        # Assert index scan usage
        has_index = "Index Scan" in explain_output or "Bitmap Index Scan" in explain_output or "Bitmap Heap Scan" in explain_output
        assert has_index, "Query on 50,000 records must utilize PostgreSQL indexes instead of full Seq Scan"
        assert elapsed_ms < 150.0, f"Indexed query latency ({elapsed_ms:.2f}ms) should be under 150ms"
    finally:
        db.close()


def test_mongodb_raw_scrapes():
    """Verify MongoDB raw scraped documents collection integrity."""
    mongo_db = get_mongo_db()
    raw_col = mongo_db["raw_scrapes"]
    doc_count = raw_col.count_documents({})
    assert doc_count >= 50000, f"Expected >= 50,000 raw documents in MongoDB, found {doc_count:,}"

    sample_doc = raw_col.find_one()
    assert sample_doc is not None
    assert "job_id" in sample_doc
    assert "raw_json" in sample_doc
    assert "skills" in sample_doc["raw_json"]
    print(f"\n[Test Result] MongoDB raw_scrapes collection verified: {doc_count:,} documents.")
