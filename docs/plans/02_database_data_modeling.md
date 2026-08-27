# Module 02: Database Schemas, Indexing & Data Modeling

Tài liệu kế hoạch triển khai và kiểm thử chi tiết cho **Module 02: Thiết Kế Cơ Sở Dữ Liệu Quan Hệ 3NF, MongoDB & Data Seeder 50,000 Records**.

---

## 1. Mục Tiêu & Phạm Vi (Scope & Objectives)

* Thiết kế lược đồ CSDL quan hệ **PostgreSQL chuẩn hóa 3NF** bằng SQLAlchemy 2.0 (Models & Relationships).
* Đánh chỉ mục tối ưu (**B-Tree Index, Composite Index**) cho các trường hay lọc (`salary`, `location`, `category_id`, `created_at`).
* Thiết kế Schema **MongoDB** lưu trữ dữ liệu crawled thô (`raw_scrapes`) với metadata không cấu trúc.
* Xây dựng script **Data Seeder** sinh tự động **50,000 bài tuyển dụng thực tế** (IT, Full-Stack, AI, Data) với tốc độ cao (Batch Ingestion).

---

## 2. Thiết Kế Lược Đồ Dữ Liệu (Schema Design)

### 2.1 PostgreSQL Relational Model (3NF)

```mermaid
erDiagram
    COMPANIES ||--o{ JOB_LISTINGS : "employs"
    CATEGORIES ||--o{ JOB_LISTINGS : "classifies"
    JOB_LISTINGS ||--o{ JOB_SKILLS : "requires"
    SKILLS ||--o{ JOB_SKILLS : "tagged_in"

    COMPANIES {
        uuid id PK
        string name
        string website
        string logo_url
        string location
        timestamp created_at
    }

    CATEGORIES {
        int id PK
        string name UK
        string slug UK
    }

    SKILLS {
        int id PK
        string name UK
        string category
    }

    JOB_LISTINGS {
        uuid id PK
        uuid company_id FK
        int category_id FK
        string title
        text description
        text requirements
        int min_salary
        int max_salary
        string currency
        string location
        string employment_type
        string experience_level
        boolean is_remote
        boolean is_active
        timestamp posted_at
        timestamp created_at
    }

    JOB_SKILLS {
        uuid job_id FK, PK
        int skill_id FK, PK
    }
```

### 2.2 Chiến Lược Indexing trong PostgreSQL
```sql
-- Đơn chỉ mục B-Tree cho các trường tìm kiếm theo khoảng và thời gian
CREATE INDEX idx_jobs_salary ON job_listings(min_salary, max_salary);
CREATE INDEX idx_jobs_posted_at ON job_listings(posted_at DESC);
CREATE INDEX idx_jobs_location ON job_listings(location);

-- Composite Index cho bộ lọc danh mục và trạng thái hoạt động
CREATE INDEX idx_jobs_category_active ON job_listings(category_id, is_active) WHERE is_active = TRUE;
```

### 2.3 MongoDB Raw Data Schema (`job_raw_db.raw_scrapes`)
```json
{
  "_id": "ObjectId",
  "source_platform": "vietnamworks | itviec | linkedin | job_aggregator_seed",
  "external_id": "string",
  "raw_html": "string (optional)",
  "raw_json": {
    "tags": ["Python", "FastAPI", "Docker"],
    "benefits": ["Hybrid 2 days", "MacBook Pro M3", "Health insurance"],
    "raw_salary_text": "Up to $2500"
  },
  "crawled_at": "ISODate",
  "sync_status": "synced | pending | failed"
}
```

---

## 3. Cấu Trúc Thư Mục & File Tạo Mới

```
backend/
├── app/
│   ├── core/
│   │   ├── database.py           # SQLAlchemy Engine & SessionLocal
│   │   └── mongo.py              # PyMongo / Motor Client
│   └── models/
│       ├── __init__.py
│       ├── company.py            # Company ORM Entity
│       ├── category.py           # Category ORM Entity
│       ├── skill.py              # Skill & JobSkill Entities
│       └── job.py                # JobListing ORM Entity (Indexes configured)
└── scripts/
    └── seeders/
        ├── seed_all.py           # Master seeding script (Batch insert 50k jobs)
        └── mock_data_generator.py # Sinh dữ liệu ngẫu nhiên chân thực (Faker)
```

---

## 4. Các Bước Triển Khai Chi Tiết (Atomic Steps)

- [ ] **Bước 2.1**: Cấu hình kết nối PostgreSQL (`database.py`) và MongoDB (`mongo.py`) trong `app/core/`.
- [ ] **Bước 2.2**: Khởi tạo các SQLAlchemy Models (`Company`, `Category`, `Skill`, `JobListing`, `JobSkill`) với đầy đủ quan hệ Foreign Key, Check Constraints và Index declarations.
- [ ] **Bước 2.3**: Viết script `mock_data_generator.py` sử dụng thư viện `Faker` tạo dữ liệu chuẩn format tech stack (Python, React, Solr, Docker, AI, etc.).
- [ ] **Bước 2.4**: Viết script `seed_all.py` sử dụng `bulk_insert_mappings` / `bulk_save_objects` để chèn **50,000 records** vào PostgreSQL và MongoDB trong vòng dưới 30 giây.
- [ ] **Bước 2.5**: Viết Unit & Integration Tests cho Model và Queries.

---

## 5. Kế Hoạch Kiểm Thử Toàn Diện (Testing Strategy)

### 5.1 Test Schema & Constraints (`backend/tests/test_database_models.py`)
```python
import pytest
from sqlalchemy import text
from app.core.database import SessionLocal, engine
from app.models.job import JobListing
from app.models.company import Company
from app.models.category import Category

def test_database_connection():
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1")).scalar()
        assert result == 1, "PostgreSQL connection failed"

def test_job_listing_constraints():
    db = SessionLocal()
    try:
        # Kiểm tra đếm số lượng bản ghi sau khi seed
        job_count = db.query(JobListing).count()
        assert job_count >= 50000, f"Expected >= 50,000 jobs, found {job_count}"
        
        # Kiểm tra quan hệ ForeignKey
        first_job = db.query(JobListing).first()
        assert first_job.company is not None, "Job listing must belong to a company"
        assert first_job.category is not None, "Job listing must have a category"
    finally:
        db.close()

def test_query_performance_on_indexed_fields():
    db = SessionLocal()
    try:
        # Thực thi query tìm kiếm có điều kiện lọc phức tạp
        result = db.execute(text("""
            EXPLAIN ANALYZE 
            SELECT * FROM job_listings 
            WHERE min_salary >= 1000 AND max_salary <= 3000 
              AND location = 'Ho Chi Minh' 
              AND is_active = TRUE 
            ORDER BY posted_at DESC 
            LIMIT 20;
        """)).fetchall()
        
        # Kiểm tra xem Postgres có sử dụng Index Scan thay vì Seq Scan toàn bộ 50,000 rows không
        explain_output = "\n".join([str(row[0]) for row in result])
        print("EXPLAIN Output:\n", explain_output)
        assert "Index Scan" in explain_output or "Bitmap Index Scan" in explain_output, \
            "Query should utilize B-Tree indexes for fast execution"
    finally:
        db.close()
```

*Lệnh thực thi:*
```bash
cd backend
uv run pytest tests/test_database_models.py -v
```

---

## 6. Tiêu Chuẩn Hoàn Thành (Definition of Done)

1. PostgreSQL khởi tạo thành công 5 bảng với đầy đủ Foreign Keys và B-Tree Indexes.
2. Script `seed_all.py` nạp thành công **50,000 bài tuyển dụng** vào PostgreSQL và MongoDB.
3. Câu query lọc đa điều kiện trên 50,000 bản ghi thực thi với thời gian Execution Time $< 10\text{ms}$ nhờ Index Scan.
4. Toàn bộ test suite trong `tests/test_database_models.py` pass 100%.
5. Cập nhật `PROGRESS.md`.
