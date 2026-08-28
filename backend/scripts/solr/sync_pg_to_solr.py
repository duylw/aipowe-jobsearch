#!/usr/bin/env python3
"""
Job Aggregator - PostgreSQL to Apache Solr Inverted Index Sync Script
Batch streams 50,000 job records from PostgreSQL and indexes them into Apache Solr 9.x Core.
"""

import sys
import os
import time
from typing import List, Dict, Any

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from sqlalchemy.orm import joinedload, selectinload
from app.core.database import SessionLocal
from app.core.solr import get_solr_client
from app.models.job import JobListing

BATCH_SIZE = 2500


def sync_pg_to_solr(force_clean: bool = True):
    start_time = time.perf_counter()
    solr = get_solr_client()

    print("=" * 70)
    print(f"[*] Starting Batch Synchronization from PostgreSQL to Apache Solr...")
    print(f"    Target Solr Core: {solr.base_url}")
    print("=" * 70)

    if force_clean:
        print("[1/3] Clearing existing Solr index...")
        solr.delete_all(commit=True)
        print("      [OK] Solr index cleared.")

    db = SessionLocal()
    try:
        total_jobs = db.query(JobListing).count()
        print(f"[2/3] Found {total_jobs:,} job listings in PostgreSQL. Preparing batch sync...")

        indexed_count = 0
        offset = 0

        while offset < total_jobs:
            batch_query = (
                db.query(JobListing)
                .options(
                    joinedload(JobListing.company),
                    joinedload(JobListing.category),
                    selectinload(JobListing.skills)
                )
                .order_by(JobListing.posted_at.desc(), JobListing.id.desc())
                .offset(offset)
                .limit(BATCH_SIZE)
                .all()
            )

            if not batch_query:
                break

            solr_docs: List[Dict[str, Any]] = []
            for job in batch_query:
                skill_names = [s.name for s in job.skills]
                comp_name = job.company.name if job.company else "Unknown Company"
                cat_name = job.category.name if job.category else "Uncategorized"

                doc = {
                    "id": str(job.id),
                    "company_id": str(job.company_id),
                    "category_id": job.category_id,
                    "category_name": cat_name,
                    "category_facet": cat_name,
                    "title": job.title,
                    "description": job.description,
                    "requirements": job.requirements or "",
                    "company_name": comp_name,
                    "company_facet": comp_name,
                    "location": job.location,
                    "location_facet": job.location,
                    "skills": skill_names,
                    "skills_facet": skill_names,
                    "experience_level": job.experience_level,
                    "employment_type": job.employment_type,
                    "min_salary": job.min_salary or 0,
                    "max_salary": job.max_salary or 0,
                    "currency": job.currency,
                    "is_remote": job.is_remote,
                    "is_active": job.is_active,
                    "posted_at": job.posted_at.strftime("%Y-%m-%dT%H:%M:%SZ") if job.posted_at else None,
                    "created_at": job.created_at.strftime("%Y-%m-%dT%H:%M:%SZ") if job.created_at else None
                }
                solr_docs.append(doc)

            # Send batch to Solr (commit on last batch)
            is_last_batch = (offset + BATCH_SIZE) >= total_jobs
            solr.add_documents(solr_docs, commit=is_last_batch)

            indexed_count += len(solr_docs)
            offset += BATCH_SIZE
            print(f"      -> Indexed batch: {indexed_count:,} / {total_jobs:,} documents...")

        # Final commit to ensure all docs are searchable immediately
        solr.add_documents([], commit=True)
        print(f"[3/3] [OK] Successfully indexed {indexed_count:,} documents into Solr Inverted Index.")

    except Exception as e:
        print(f"[ERROR] Sync failed: {e}")
        raise e
    finally:
        db.close()

    elapsed = time.perf_counter() - start_time
    print("=" * 70)
    print(f">>> SOLR SYNC COMPLETED in {elapsed:.2f} seconds ({indexed_count/elapsed:.0f} docs/sec) <<<")
    print("=" * 70)


if __name__ == "__main__":
    sync_pg_to_solr(force_clean=True)
