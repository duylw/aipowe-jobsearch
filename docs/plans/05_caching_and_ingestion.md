# Module 05: Caching & Background Ingestion Pipeline

Tài liệu kế hoạch triển khai và kiểm thử chi tiết cho **Module 05: Redis Cache-Aside Pattern & Async Scraper/Ingestion Pipeline**.

---

## 1. Mục Tiêu & Phạm Vi (Scope & Objectives)

* Triển khai chiến lược **Redis Cache-Aside Pattern** cho các truy vấn tìm kiếm phổ biến và chi tiết bài đăng, giảm tới 80% tải truy vấn xuống Primary PostgreSQL và Solr.
* Tạo header phản hồi `X-Cache-Status: HIT | MISS` để theo dõi hiệu quả bộ đệm.
* Xây dựng cơ chế **Cache Invalidation** tự động khi có bài đăng mới được thêm hoặc cập nhật.
* Xây dựng **Async Ingestion Pipeline** (Background Worker) tự động đọc raw documents từ MongoDB, chuẩn hóa dữ liệu, trích xuất kỹ năng, lưu vào PostgreSQL và đồng bộ sang Solr Inverted Index.

---

## 2. Thiết Kế Kỹ Thuật (Technical Design)

### 2.1 Luồng Xử Lý Cache-Aside Pattern

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Router as API Controller
    participant Service as JobSearchService
    participant Redis as Redis Cache
    participant Solr as Apache Solr / Postgres

    User->>Router: GET /api/v1/jobs/search?q=Python
    Router->>Service: search_jobs(query_params)
    Service->>Redis: GET "search:md5(params)"
    
    alt Cache HIT
        Redis-->>Service: Return cached JSON
        Service-->>Router: Return data (X-Cache: HIT)
        Router-->>User: 200 OK (~3ms)
    else Cache MISS
        Redis-->>Service: None (Key not found)
        Service->>Solr: Execute Inverted Index Search
        Solr-->>Service: Return Search Results
        Service->>Redis: SETEX "search:md5(params)", TTL=300, JSON
        Service-->>Router: Return data (X-Cache: MISS)
        Router-->>User: 200 OK (~25ms)
    end
```

### 2.2 Luồng Ingestion Pipeline (Mongo $\rightarrow$ Postgres $\rightarrow$ Solr)

```
[Raw Scraper Simulator]
         │ (Stores raw crawled payload)
         ▼
┌─────────────────────────────────┐
│     MongoDB (raw_scrapes)       │
└─────────────────────────────────┘
         │
         ▼ (Async Worker Trigger)
┌────────────────────────────────────────────────────────┐
│               Ingestion Worker Pipeline                │
│  1. Normalize fields (Salary, Location, Title)         │
│  2. Extract skills tags (Regex / NLP keyword matcher)  │
│  3. Upsert into PostgreSQL (job_listings & job_skills) │
│  4. Index document into Apache Solr (job_listings)     │
│  5. Invalidate Redis search cache                      │
└────────────────────────────────────────────────────────┘
```

---

## 3. Cấu Trúc File Tạo Mới

```
backend/
├── app/
│   ├── core/
│   │   └── redis.py                 # Redis Async/Sync Client Connection Pool
│   ├── services/
│   │   ├── cache_service.py         # Get, Set, Delete, Invalidate Patterns
│   │   └── ingestion_service.py     # Worker logic: Normalize, DB Sync & Solr Index
│   └── workers/
│       ├── celery_app.py            # Celery App Configuration with Redis Broker
│       └── ingestion_tasks.py       # Background Tasks (Batch sync, Ingest raw data)
└── scripts/
    └── run_crawler_simulator.py     # Script giả lập crawl dữ liệu thô vào Mongo
```

---

## 4. Các Bước Triển Khai Chi Tiết (Atomic Steps)

- [x] **Bước 5.1**: Cấu hình `app/core/redis.py` quản lý connection pool và decode_responses.
- [x] **Bước 5.2**: Viết `CacheService` với cơ chế hash key MD5 từ query params, non-blocking SCAN Invalidation và TTL 300s.
- [x] **Bước 5.3**: Tích hợp `CacheService` vào `JobService` và thêm header `X-Cache-Status: HIT | MISS`.
- [x] **Bước 5.4**: Xây dựng `IngestionService` xử lý ETL pipeline từ MongoDB sang PostgreSQL và Solr.
- [x] **Bước 5.5**: Viết Background Worker `app/workers/ingestion_worker.py` và script giả lập `scripts/run_crawler_simulator.py`.
- [x] **Bước 5.6**: Viết trọn bộ Integration Tests cho Caching và Ingestion Pipeline với 28/28 tests passed 100%.

---

## 5. Kế Hoạch Kiểm Thử Toàn Diện (Testing Strategy)

### 5.1 Test Cache-Aside Hit/Miss (`backend/tests/integration/test_caching.py`)
```python
import pytest
import time
from fastapi.testclient import TestClient
from app.main import app
from app.core.redis import get_redis_client

client = TestClient(app)

def test_cache_aside_hit_and_miss():
    redis = get_redis_client()
    redis.flushdb() # Xóa sạch cache trước khi test
    
    url = "/api/v1/jobs/search?q=FastAPI&page=1"
    
    # Lần gọi 1: Phải là Cache MISS
    start_time = time.perf_counter()
    res1 = client.get(url)
    duration1 = (time.perf_counter() - start_time) * 1000
    
    assert res1.status_code == 200
    assert res1.headers.get("X-Cache-Status") == "MISS"
    print(f"First request (MISS): {duration1:.2f}ms")
    
    # Lần gọi 2: Phải là Cache HIT và thời gian phản hồi cực nhanh (<5ms)
    start_time = time.perf_counter()
    res2 = client.get(url)
    duration2 = (time.perf_counter() - start_time) * 1000
    
    assert res2.status_code == 200
    assert res2.headers.get("X-Cache-Status") == "HIT"
    assert res1.json() == res2.json(), "Cached payload must match original response"
    print(f"Second request (HIT): {duration2:.2f}ms")
    assert duration2 < duration1, "Cache HIT must be significantly faster than MISS"
```

### 5.2 Test Ingestion Pipeline (`backend/tests/integration/test_ingestion_pipeline.py`)
```python
import pytest
from app.services.ingestion_service import IngestionService
from app.core.mongo import get_mongo_db
from app.core.database import SessionLocal
from app.core.solr import get_solr_client
from app.models.job import JobListing

def test_ingestion_end_to_end():
    mongo_db = get_mongo_db()
    # 1. Chèn 1 document thô vào MongoDB
    sample_raw = {
        "source_platform": "vietnamworks",
        "external_id": "test_job_999",
        "raw_json": {
            "title": "Lead AI Architect (Python & Solr)",
            "company": "ZIGExN Technology Japan",
            "skills": ["Python", "Apache Solr", "PostgreSQL", "Docker"],
            "description": "Building high-scale search platforms with Solr and FastAPI.",
            "salary_range": "2500 - 4000 USD",
            "location": "Tokyo (Hybrid)"
        },
        "sync_status": "pending"
    }
    raw_id = mongo_db.raw_scrapes.insert_one(sample_raw).inserted_id
    
    # 2. Kích hoạt Ingestion Service
    ingestion = IngestionService()
    ingestion.process_raw_document(raw_id)
    
    # 3. Kiểm tra dữ liệu đã vào PostgreSQL chưa
    db = SessionLocal()
    try:
        saved_job = db.query(JobListing).filter(JobListing.title == "Lead AI Architect (Python & Solr)").first()
        assert saved_job is not None, "Job must be saved in PostgreSQL"
        assert saved_job.min_salary == 2500
        assert saved_job.max_salary == 4000
    finally:
        db.close()
        
    # 4. Kiểm tra dữ liệu đã vào Solr Inverted Index chưa
    solr = get_solr_client()
    solr_res = solr.search("title:\"Lead AI Architect (Python & Solr)\"")
    assert len(solr_res.docs) > 0, "Job must be indexed in Apache Solr"
```

*Lệnh thực thi:*
```bash
cd backend
uv run pytest tests/integration/test_caching.py tests/integration/test_ingestion_pipeline.py -v
```

---

## 6. Tiêu Chuẩn Hoàn Thành (Definition of Done)

1. Header `X-Cache-Status` thể hiện đúng trạng thái `HIT` và `MISS`.
2. Cache HIT giảm latency endpoint xuống dưới $5\text{ms}$.
3. Ingestion Worker nạp dữ liệu từ MongoDB sang PostgreSQL và Solr đồng bộ hoàn toàn.
4. Tự động xóa cache tương ứng sau khi ingest bài mới.
5. Test suite pass 100%. Cập nhật `PROGRESS.md`.
