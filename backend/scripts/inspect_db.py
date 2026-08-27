import os
import sys
import json

# Ensure UTF-8 output on Windows console
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.core.database import SessionLocal
from app.core.mongo import get_mongo_db
from app.models.job import JobListing
from app.models.company import Company
from app.models.category import Category


def inspect_postgresql():
    print("=" * 80)
    print(" [1] POSTGRESQL (job_aggregator) - METRICS & SAMPLE DATA")
    print("=" * 80)
    db = SessionLocal()
    try:
        total_jobs = db.query(JobListing).count()
        total_companies = db.query(Company).count()
        total_categories = db.query(Category).count()
        
        print(f" * Total Job Listings: {total_jobs:,}")
        print(f" * Total Companies:    {total_companies:,}")
        print(f" * Total Categories:   {total_categories:,}")
        print("-" * 80)
        print(" >> TOP 3 RECENT JOB LISTINGS:")
        
        sample_jobs = db.query(JobListing).order_by(JobListing.posted_at.desc()).limit(3).all()
        for i, j in enumerate(sample_jobs, 1):
            skills = [s.name for s in j.skills]
            print(f"\n [{i}] Title: {j.title}")
            print(f"     Company: {j.company.name} | Location: {j.location} (Remote: {j.is_remote})")
            print(f"     Salary: ${j.min_salary:,} - ${j.max_salary:,} {j.currency} | Level: {j.experience_level}")
            print(f"     Required Skills: {skills}")
            print(f"     Description: {j.description[:120]}...")
    finally:
        db.close()


def inspect_mongodb():
    print("\n" + "=" * 80)
    print(" [2] MONGODB (job_raw_db.raw_scrapes) - RAW CRAWLED DOCUMENT")
    print("=" * 80)
    mongo_db = get_mongo_db()
    raw_col = mongo_db["raw_scrapes"]
    total_raw = raw_col.count_documents({})
    print(f" * Total Raw Documents: {total_raw:,}")
    print("-" * 80)
    print(" >> SAMPLE RAW DOCUMENT PAYLOAD:")
    
    sample_doc = raw_col.find_one()
    if sample_doc:
        sample_doc["_id"] = str(sample_doc["_id"])
        print(json.dumps(sample_doc, indent=2, ensure_ascii=False, default=str))
    print("=" * 80)


if __name__ == "__main__":
    inspect_postgresql()
    inspect_mongodb()
