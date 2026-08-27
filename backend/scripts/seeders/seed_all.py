import sys
import os
import time
import uuid
import random
from datetime import datetime, timedelta, timezone

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from sqlalchemy import text
from app.core.database import engine, Base, SessionLocal
from app.core.mongo import get_mongo_db
from app.models.company import Company
from app.models.category import Category
from app.models.skill import Skill, job_skills
from app.models.job import JobListing
from scripts.seeders.mock_data_generator import (
    CATEGORIES, SKILLS_BY_CATEGORY, LOCATIONS, EXPERIENCE_LEVELS,
    EMPLOYMENT_TYPES, TITLE_TEMPLATES, SAMPLE_COMPANIES,
    get_salary_range, generate_job_description, fake
)

TOTAL_JOBS_TO_SEED = 50000
TOTAL_COMPANIES = 500
BATCH_SIZE = 5000


def seed_database(force: bool = False):
    start_time = time.perf_counter()
    print("=" * 70)
    print(f"[*] Starting Database Seeding ({TOTAL_JOBS_TO_SEED:,} jobs target)...")
    print("=" * 70)

    # 1. Create PostgreSQL Tables if not exist
    print("[1/5] Creating PostgreSQL tables and indexes...")
    Base.metadata.create_all(bind=engine)
    print("      [OK] PostgreSQL tables verified.")

    db = SessionLocal()
    try:
        current_job_count = db.query(JobListing).count()
        print(f"      Current job listings in PostgreSQL: {current_job_count:,}")

        if current_job_count >= TOTAL_JOBS_TO_SEED and not force:
            print(f">>> Database already contains {current_job_count:,} jobs. Seeding skipped.")
            print("    (Pass --force to re-seed and overwrite)")
            return

        if force and current_job_count > 0:
            print("      [!] Force flag detected. Truncating existing data...")
            db.execute(text("TRUNCATE TABLE job_skills, job_listings, companies, categories, skills RESTART IDENTITY CASCADE;"))
            db.commit()
            print("      [OK] Data truncated.")

        # 2. Seed Categories
        print("[2/5] Seeding Categories...")
        category_objects = [Category(name=c["name"], slug=c["slug"]) for c in CATEGORIES]
        db.bulk_save_objects(category_objects)
        db.commit()
        all_categories = db.query(Category).all()
        category_ids = [c.id for c in all_categories]
        print(f"      [OK] Seeded {len(all_categories)} categories.")

        # 3. Seed Skills
        print("[3/5] Seeding Skills...")
        skill_objects = []
        all_skill_names = []
        for cat_name, skills in SKILLS_BY_CATEGORY.items():
            for s_name in skills:
                if s_name not in all_skill_names:
                    all_skill_names.append(s_name)
                    skill_objects.append(Skill(name=s_name, category=cat_name))
        db.bulk_save_objects(skill_objects)
        db.commit()
        all_skills = db.query(Skill).all()
        skill_id_map = {s.id: s.name for s in all_skills}
        skill_ids = list(skill_id_map.keys())
        print(f"      [OK] Seeded {len(all_skills)} distinct skills.")

        # 4. Seed Companies
        print(f"[4/5] Seeding {TOTAL_COMPANIES} Companies...")
        company_records = []
        company_ids = []
        for i in range(TOTAL_COMPANIES):
            c_id = uuid.uuid4()
            company_ids.append(c_id)
            if i < len(SAMPLE_COMPANIES):
                name = SAMPLE_COMPANIES[i]
            else:
                name = f"{fake.company()} {random.choice(['Technology', 'AI Labs', 'Digital', 'Solutions', 'Software'])}"
            
            company_records.append({
                "id": c_id,
                "name": name,
                "website": f"https://{fake.domain_name()}",
                "logo_url": f"https://picsum.photos/seed/{i}/120/120",
                "location": random.choice(LOCATIONS),
                "created_at": datetime.now(timezone.utc)
            })

        db.execute(Company.__table__.insert(), company_records)
        db.commit()
        print(f"      [OK] Seeded {len(company_ids)} companies.")

        # 5. Seed 50,000 Job Listings in Batches
        print(f"[5/5] Generating & Batch Inserting {TOTAL_JOBS_TO_SEED:,} Jobs and MongoDB raw documents...")
        mongo_db = get_mongo_db()
        raw_scrapes_col = mongo_db["raw_scrapes"]
        if force:
            raw_scrapes_col.delete_many({})

        flat_skills_list = [s.name for s in all_skills]
        now = datetime.now(timezone.utc)

        total_inserted = 0
        all_job_skills = []
        
        for batch_start in range(0, TOTAL_JOBS_TO_SEED, BATCH_SIZE):
            batch_jobs = []
            batch_mongo_docs = []
            batch_job_skills = []

            for _ in range(BATCH_SIZE):
                job_id = uuid.uuid4()
                comp_id = random.choice(company_ids)
                cat_id = random.choice(category_ids)
                level = random.choice(EXPERIENCE_LEVELS)
                loc = random.choice(LOCATIONS)
                emp_type = random.choice(EMPLOYMENT_TYPES)
                is_rem = loc == "Remote" or random.random() < 0.3
                
                # Pick 2-5 skills
                assigned_skill_ids = random.sample(skill_ids, k=random.randint(2, 5))
                assigned_skill_names = [skill_id_map[sid] for sid in assigned_skill_ids]

                # Format title
                tech1 = assigned_skill_names[0]
                tech2 = assigned_skill_names[1] if len(assigned_skill_names) > 1 else "Cloud"
                template = random.choice(TITLE_TEMPLATES)
                title = template.format(level=level, tech=tech1, tech2=tech2)

                min_salary, max_salary = get_salary_range(level)
                desc, reqs = generate_job_description(title, assigned_skill_names, loc, level)
                
                posted_date = now - timedelta(days=random.randint(0, 90), hours=random.randint(0, 23))

                # PostgreSQL Dict
                batch_jobs.append({
                    "id": job_id,
                    "company_id": comp_id,
                    "category_id": cat_id,
                    "title": title,
                    "description": desc,
                    "requirements": reqs,
                    "min_salary": min_salary,
                    "max_salary": max_salary,
                    "currency": "USD",
                    "location": loc,
                    "employment_type": emp_type,
                    "experience_level": level,
                    "is_remote": is_rem,
                    "is_active": True,
                    "posted_at": posted_date,
                    "created_at": posted_date
                })

                # Junction records
                for sid in assigned_skill_ids:
                    batch_job_skills.append({"job_id": job_id, "skill_id": sid})

                # MongoDB Raw Scrape document
                batch_mongo_docs.append({
                    "job_id": str(job_id),
                    "source_platform": random.choice(["vietnamworks", "itviec", "linkedin", "direct_aggregator"]),
                    "raw_json": {
                        "title": title,
                        "skills": assigned_skill_names,
                        "salary_text": f"${min_salary:,} - ${max_salary:,} USD",
                        "location": loc,
                        "is_remote": is_rem,
                        "description": desc,
                        "raw_tags": [level, emp_type, loc] + assigned_skill_names
                    },
                    "crawled_at": posted_date,
                    "sync_status": "synced"
                })

            # Execute PostgreSQL Batch Insert
            db.execute(JobListing.__table__.insert(), batch_jobs)
            db.execute(job_skills.insert(), batch_job_skills)
            db.commit()

            # Execute MongoDB Batch Insert
            raw_scrapes_col.insert_many(batch_mongo_docs, ordered=False)

            total_inserted += BATCH_SIZE
            print(f"      -> Inserted batch: {total_inserted:,} / {TOTAL_JOBS_TO_SEED:,} jobs...")

        print(f"      [OK] Successfully seeded {total_inserted:,} jobs in PostgreSQL & MongoDB.")

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Seeding failed: {e}")
        raise e
    finally:
        db.close()

    elapsed = time.perf_counter() - start_time
    print("=" * 70)
    print(f">>> SEEDING COMPLETE in {elapsed:.2f} seconds ({TOTAL_JOBS_TO_SEED/elapsed:.0f} jobs/sec) <<<")
    print("=" * 70)


if __name__ == "__main__":
    force_flag = "--force" in sys.argv
    seed_database(force=force_flag)
