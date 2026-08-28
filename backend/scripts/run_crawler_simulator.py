#!/usr/bin/env python3
"""
Crawler Simulator & Ingestion Pipeline Runner
Simulates raw scraped job postings into MongoDB, then runs the Ingestion Pipeline.
"""

import sys
import os
from datetime import datetime, timezone

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.mongo import get_mongo_db
from app.services.ingestion_service import IngestionService

SAMPLE_SCRAPES = [
    {
        "source_platform": "vietnamworks",
        "external_id": "scrape_vnw_001",
        "raw_json": {
            "title": "Principal Distributed Systems Engineer",
            "company": "ZIGExN Global Technology",
            "company_website": "https://zigexn.vn",
            "category": "Software Engineering",
            "skills": ["Python", "Apache Solr", "PostgreSQL", "Redis", "Docker"],
            "description": "Architect high-throughput job aggregation platforms with sub-20ms search latency.",
            "requirements": "5+ years with Inverted Index search engines and distributed databases.",
            "salary_range": "$3500 - $5500 USD",
            "location": "Ho Chi Minh (Hybrid)",
            "employment_type": "Full-time",
            "experience_level": "Lead",
            "is_remote": False
        },
        "sync_status": "pending",
        "crawled_at": datetime.now(timezone.utc)
    },
    {
        "source_platform": "remoteok",
        "external_id": "scrape_rok_002",
        "raw_json": {
            "title": "Senior AI Search & Matching Engineer",
            "company": "Tokyo AI Labs",
            "company_website": "https://tokyoai.jp",
            "category": "AI / Machine Learning",
            "skills": ["Python", "FastAPI", "Vector Embeddings", "BM25", "Redis"],
            "description": "Build hybrid search matching algorithms using Reciprocal Rank Fusion.",
            "requirements": "Strong experience with hybrid search, LLMs, and Python async web frameworks.",
            "salary_range": "4000 - 6500 USD",
            "location": "Remote",
            "employment_type": "Full-time",
            "experience_level": "Senior",
            "is_remote": True
        },
        "sync_status": "pending",
        "crawled_at": datetime.now(timezone.utc)
    }
]


def main():
    print("=" * 70)
    print("[*] Simulating Raw Web Scraper into MongoDB 'raw_scrapes'...")
    print("=" * 70)

    mongo_db = get_mongo_db()
    inserted_ids = []

    for item in SAMPLE_SCRAPES:
        res = mongo_db.raw_scrapes.insert_one(item)
        inserted_ids.append(res.inserted_id)
        print(f"    [+] Inserted raw scrape doc: '{item['raw_json']['title']}' (_id: {res.inserted_id})")

    print("\n[*] Triggering Ingestion Pipeline to process pending documents...")
    ingestion_service = IngestionService()
    processed_count = ingestion_service.process_all_pending(limit=10)

    print(f"    [OK] Ingestion Pipeline processed {processed_count} raw documents into PostgreSQL & Solr.")
    print("=" * 70)


if __name__ == "__main__":
    main()
