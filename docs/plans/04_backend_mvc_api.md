# Module 04: Backend MVC & Core API Services (FastAPI Layered)

Tài liệu kế hoạch triển khai và kiểm thử chi tiết cho **Module 04: Kiến Trúc Phân Lớp MVC (FastAPI, Routers, Services, Repositories, Pydantic DTOs)**.

---

## 1. Mục Tiêu & Phạm Vi (Scope & Objectives)

* Xây dựng Backend API bằng **FastAPI** tuân thủ nghiêm ngặt mô hình **Clean Layered MVC**:
  $$\text{Router (Controller)} \longrightarrow \text{Service Layer} \longrightarrow \text{Repository Layer} \longrightarrow \text{ORM Models}$$
* Định nghĩa toàn bộ Data Transfer Objects (**Pydantic v2 Schemas**) cho request validation và response serialization.
* Triển khai cơ chế **Dependency Injection** (`fastapi.Depends`) giúp tách biệt module và dễ dàng mock khi viết Unit Test.
* Xây dựng hệ thống **Centralized Exception Handling** và Timing Middleware (đo thời gian xử lý từng request).
* Cung cấp bộ RESTful APIs hoàn chỉnh cho việc quản lý bài đăng, công ty, danh mục và tìm kiếm.

---

## 2. Thiết Kế Kiến Trúc & Cấu Trúc Thư Mục

```
backend/
├── app/
│   ├── main.py                       # FastAPI entrypoint & middleware configuration
│   ├── core/
│   │   ├── config.py                 # Pydantic Settings (.env loader)
│   │   ├── dependencies.py           # Dependency Injection providers (DB, Solr, Redis)
│   │   └── exceptions.py             # Custom Exception classes & Global Handlers
│   ├── schemas/
│   │   ├── common.py                 # Pagination, Base Response wrapper
│   │   ├── job.py                    # JobCreate, JobUpdate, JobResponse, JobFilterParams
│   │   ├── company.py                # Company DTOs
│   │   └── facet.py                  # FacetResponse DTOs
│   ├── repositories/
│   │   ├── base.py                   # Generic BaseRepository (CRUD operations)
│   │   ├── job_repository.py         # SQLAlchemy Job queries (filtering, sorting)
│   │   └── company_repository.py     # SQLAlchemy Company queries
│   ├── services/
│   │   ├── job_service.py            # Business logic: list, get detail, validate, sync
│   │   └── company_service.py        # Business logic for companies
│   └── controllers/
│       ├── __init__.py
│       ├── v1/
│       │   ├── api.py                # Master API v1 Router inclusion
│       │   ├── jobs.py               # Endpoints: /api/v1/jobs (GET, POST, GET /{id})
│       │   ├── companies.py          # Endpoints: /api/v1/companies
│       │   └── health.py             # Endpoint: /api/v1/health (Multi-DB health check)
```

---

## 3. Quy Trình Luồng Dữ Liệu Chi Tiết (Data Flow)

```
[Client HTTP Request]
         │
         ▼
[app/controllers/v1/jobs.py]
  - Validate query params via Pydantic (JobFilterParams)
  - Inject JobService via Depends(get_job_service)
         │
         ▼
[app/services/job_service.py]
  - Execute business logic & validation
  - Call JobRepository for DB operations
         │
         ▼
[app/repositories/job_repository.py]
  - Execute SQLAlchemy Query / Filters on PostgreSQL
         │
         ▼
[Return Pydantic JobResponse / Pagination DTO]
```

---

## 4. Các Bước Triển Khai Chi Tiết (Atomic Steps)

- [ ] **Bước 4.1**: Khởi tạo project backend bằng `uv init --app backend` và thêm dependencies:
  ```bash
  uv add fastapi "uvicorn[standard]" sqlalchemy psycopg2-binary pymongo redis pydantic pydantic-settings httpx pysolr
  uv add --dev pytest pytest-cov httpx
  ```
- [ ] **Bước 4.2**: Thiết lập `app/core/config.py` nạp cấu hình từ `.env` với validation kiểu dữ liệu qua `pydantic-settings`.
- [ ] **Bước 4.3**: Định nghĩa các Pydantic Schemas trong `app/schemas/` (`JobResponse`, `JobFilterParams`, `PaginatedResponse`).
- [ ] **Bước 4.4**: Viết `BaseRepository` và `JobRepository` trong `app/repositories/` sử dụng SQLAlchemy Session.
- [ ] **Bước 4.5**: Viết `JobService` trong `app/services/` đảm bảo tách biệt hoàn toàn khỏi logic HTTP.
- [ ] **Bước 4.6**: Viết `app/controllers/v1/jobs.py` và đăng ký routes vào `app/main.py`.
- [ ] **Bước 4.7**: Cấu hình CORS Middleware, Request ID và Execution Time Header (`X-Process-Time`).
- [ ] **Bước 4.8**: Viết Unit Test (Mocking Repositories) và Integration Test (TestClient) chạy qua `uv run pytest`.

---

## 5. Kế Hoạch Kiểm Thử Toàn Diện (Testing Strategy)

### 5.1 Unit Test Mocking Layer (`backend/tests/unit/test_job_service.py`)
```python
import pytest
from unittest.mock import MagicMock
from app.services.job_service import JobService
from app.schemas.job import JobFilterParams

def test_job_service_get_jobs_with_pagination():
    # Mock Repository
    mock_job_repo = MagicMock()
    mock_job_repo.get_paginated.return_value = (
        [{"id": "123", "title": "Senior Python Engineer", "min_salary": 2000}], 
        100 # Total count
    )
    
    # Inject Mock vào Service
    service = JobService(job_repository=mock_job_repo)
    
    # Thực thi
    filters = JobFilterParams(page=1, page_size=10, min_salary=1500)
    result = service.get_jobs(filters)
    
    # Kiểm tra
    assert result["total"] == 100
    assert len(result["items"]) == 1
    assert result["items"][0]["title"] == "Senior Python Engineer"
    mock_job_repo.get_paginated.assert_called_once()
```

### 5.2 Integration Test qua TestClient (`backend/tests/integration/test_job_endpoints.py`)
```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "postgres" in data["services"]

def test_list_jobs_endpoint():
    response = client.get("/api/v1/jobs?page=1&page_size=10&min_salary=1000")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert len(data["items"]) <= 10

def test_get_job_detail_not_found():
    response = client.get("/api/v1/jobs/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
    assert response.json()["detail"] == "Job listing not found"
```

*Lệnh thực thi:*
```bash
cd backend
uv run pytest tests/unit/ tests/integration/ -v
```

---

## 6. Tiêu Chuẩn Hoàn Thành (Definition of Done)

1. Khởi chạy FastAPI Server thành công (`uv run uvicorn app.main:app --reload`).
2. Swagger UI hoạt động đầy đủ tại `http://localhost:8000/docs`.
3. Toàn bộ các endpoints `/api/v1/jobs`, `/api/v1/companies`, `/api/v1/health` trả về đúng định dạng JSON chuẩn.
4. Response header có kèm `X-Process-Time` (thời gian xử lý request).
5. Đạt 100% test pass trên cả Unit Test (Mocked) và Integration Test chạy qua `uv run`.
6. Cập nhật `PROGRESS.md`.
