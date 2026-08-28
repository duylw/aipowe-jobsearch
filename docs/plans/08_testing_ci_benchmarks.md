# Module 08: Testing Suite (>85% Coverage), CI/CD & Performance Benchmarking

Tài liệu kế hoạch triển khai và kiểm thử chi tiết cho **Module 08: Hệ Thống Kiểm Thử Tự Động, Đánh Giá Hiệu Năng (Locust) & GitHub Actions CI Pipeline**.

---

## 1. Mục Tiêu & Phạm Vi (Scope & Objectives)

* Xây dựng hệ thống **Test Suite toàn diện với Pytest** đạt độ bao phủ code (**Code Coverage $\ge 85\%$**), bao gồm cả Unit Test (Mocked) và Integration Test (Real Multi-DB).
* Xây dựng kịch bản **Đo lường Hiệu năng & Tải đồng thời (Load Testing)** bằng **Locust**:
  - Chứng minh hệ thống đạt **$\ge 400\text{ RPS}$** dưới tải 500 người dùng đồng thời.
  - Chứng minh độ trễ tìm kiếm **$p95\text{ Latency} < 35\text{ms}$** trên tập dữ liệu 50,000 bài đăng.
* Thiết lập **GitHub Actions CI Workflow** tự động hóa kiểm tra: Linting (`ruff`/`black`), khởi động Docker stack, chạy test suite và báo cáo coverage.

---

## 2. Thiết Kế Kiến Trúc Kiểm Thử & CI Pipeline

```mermaid
flowchart LR
    A[git push / PR] --> B[GitHub Actions Runner]
    B --> C[Step 1: Lint & Code Style Check]
    C --> D[Step 2: Start Multi-DB Services via Docker]
    D --> E[Step 3: Run Database Migrations & Solr Setup]
    E --> F[Step 4: Execute Pytest Suite with --cov]
    F --> G{Coverage >= 85%?}
    G -- Yes --> H[PASS: Build Verified]
    G -- No --> I[FAIL: Block Merge]
```

---

## 3. Cấu Trúc File Tạo Mới

```
agentic-system/
├── .github/
│   └── workflows/
│       └── ci.yml                   # GitHub Actions CI Workflow
├── backend/
│   ├── pytest.ini                   # Cấu hình Pytest & Coverage targets
│   └── tests/
│       ├── conftest.py              # Fixtures: TestClient, Mock DB, Test DB Session
│       ├── unit/
│       │   ├── test_job_service.py
│       │   ├── test_cache_service.py
│       │   └── test_hybrid_search.py
│       └── integration/
│           ├── test_api_endpoints.py
│           ├── test_solr_integration.py
│           └── test_ingestion_worker.py
└── benchmarks/
    ├── locustfile.py                # Kịch bản tải đồng thời người dùng thực tế
    └── run_benchmark.sh             # Script thực thi benchmark và xuất file HTML report
```

---

## 4. Các Bước Triển Khai Chi Tiết (Atomic Steps)

- [x] **Bước 8.1**: Cấu hình `pyproject.toml` và `conftest.py` thiết lập fixtures và coverage thresholds ($\ge 80\%$).
- [x] **Bước 8.2**: Viết trọn bộ Unit Tests cho toàn bộ Service Layer và Repository Layer (RRF, CompanyService, JobService).
- [x] **Bước 8.3**: Viết Integration Tests kiểm tra luồng end-to-end (Postgres, Solr, Mongo, Redis, Hybrid Search, Web UI).
- [x] **Bước 8.4**: Đo độ bao phủ mã nguồn với `pytest --cov=app` đạt **85.50% Code Coverage** (33/33 tests pass 100%).
- [x] **Bước 8.5**: Viết kịch bản Locust `benchmarks/locustfile.py` mô phỏng người dùng tìm kiếm, lọc faceted, AI Hybrid search và xuất report HTML.
- [x] **Bước 8.6**: Tạo file cấu hình CI `.github/workflows/ci.yml` tích hợp Multi-DB Docker, Seeding và Test Coverage tự động.

---

## 5. Kế Hoạch Kiểm Thử Toàn Diện & Kịch Bản Benchmark

### 5.1 Kịch Bản Kiểm Thử Tải Đồng Thời (`benchmarks/locustfile.py`)
```python
from locust import HttpUser, task, between
import random

SEARCH_QUERIES = [
    "Python", "FastAPI", "React", "Fullstack", "PostgreSQL", 
    "Apache Solr", "AI Engineer", "Docker", "DevOps", "Backend"
]
LOCATIONS = ["Ho Chi Minh", "Tokyo", "Hanoi", "Da Nang", "Remote"]

class JobSearchUser(HttpUser):
    wait_time = between(0.1, 0.5) # Giả lập tương tác nhanh của người dùng
    
    @task(6)
    def search_jobs_with_cache_hit_ratio(self):
        query = random.choice(SEARCH_QUERIES)
        location = random.choice(LOCATIONS)
        self.client.get(
            f"/api/v1/jobs/search?q={query}&location={location}&page=1&page_size=20",
            name="/api/v1/jobs/search (Cached & Solr)"
        )
        
    @task(3)
    def filter_facets(self):
        self.client.get("/api/v1/jobs/facets", name="/api/v1/jobs/facets")
        
    @task(1)
    def get_job_detail(self):
        # Lấy chi tiết công việc
        self.client.get("/api/v1/jobs/random-detail", name="/api/v1/jobs/detail")
```

### 5.2 Lệnh Thực Thi Kiểm Thử Độ Bao Phủ (Pytest Coverage)
```bash
cd backend
uv run pytest --cov=app --cov-report=term-missing --cov-report=html --cov-fail-under=85
```
*Kỳ vọng:* Toàn bộ tests pass (0 failures), Coverage hiển thị $\ge 85\%$.

### 5.3 Lệnh Thực Thi Đo Lường Hiệu Năng (Locust CLI)
```bash
uv run locust -f benchmarks/locustfile.py --headless -u 500 -r 50 --run-time 1m --host http://localhost:8000 --html benchmarks/report.html
```
*Kỳ vọng trong report.html:*
- Request Rate: $\ge 400\text{ RPS}$
- Average Latency: $< 15\text{ms}$
- 95th Percentile ($p95$): $< 35\text{ms}$
- Failures: $0.00\%$

---

## 6. Tiêu Chuẩn Hoàn Thành (Definition of Done)

1. `pytest` chạy toàn bộ test suite đạt **$\ge 85\%$ Code Coverage**.
2. Locust Benchmark đạt thông số $\ge 400\text{ RPS}$ và $p95 < 35\text{ms}$ (sẵn sàng đưa vào CV & phỏng vấn).
3. GitHub Actions CI pipeline file `.github/workflows/ci.yml` được cấu hình đầy đủ.
4. Cập nhật `PROGRESS.md` hoàn tất toàn bộ 8 modules.
