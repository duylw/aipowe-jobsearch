# Module 05b: GitHub Actions CI/CD Automated Workflow Pipeline

Tài liệu kế hoạch triển khai và kiểm thử chi tiết cho **Module 05b: Thiết Lập CI/CD Pipeline Tự Động Hóa Với GitHub Actions & Astral `uv`**.

---

## 1. Mục Tiêu & Phạm Vi (Scope & Objectives)

* Xây dựng **GitHub Actions Continuous Integration (CI) Workflow** tự động kích hoạt mỗi khi có `push` hoặc `pull_request` vào nhánh `main`.
* Khởi động toàn bộ hạ tầng **Multi-DB Services** (PostgreSQL 16, Apache Solr 9.4, MongoDB 7.0, Redis 7.2) trên GitHub Runner thông qua `docker compose`.
* Sử dụng **Astral `uv` Action** (`astral-sh/setup-uv@v5`) để nạp môi trường Python và cache dependencies siêu tốc (< 10 giây).
* Tự động khởi tạo Solr Schema, nạp dữ liệu kiểm thử, và thực thi toàn bộ **28+ Pytest Test Suite** (Unit & Integration Tests).
* Báo cáo **Code Coverage $(\ge 85\%)$** và gắn **CI Status Badge** vào `README.md`.

---

## 2. Thiết Kế Kiến Trúc GitHub Actions CI Pipeline

```mermaid
flowchart TD
    A[GitHub Push / Pull Request] --> B[GitHub Runner: ubuntu-latest]
    B --> C[Step 1: Checkout Repository]
    C --> D[Step 2: Install Astral uv via setup-uv]
    D --> E[Step 3: Start Multi-DB via docker compose up -d]
    E --> F[Step 4: Bootstrap Solr Schema & Seed Test Data]
    F --> G[Step 5: Run Pytest Suite with Coverage]
    G --> H{All Tests Passed & Coverage >= 85%?}
    H -->|YES| I[🟢 Build SUCCESS & Upload Artifacts]
    H -->|NO| J[🔴 Build FAILED & Block Merge]
```

---

## 3. Cấu Trúc File Tạo Mới & Thay Đổi

```
agentic-system/
├── .github/
│   └── workflows/
│       └── ci.yml                   # GitHub Actions CI Workflow Configuration
├── backend/
│   ├── pyproject.toml               # Cấu hình pytest-cov threshold (>=85%)
│   └── scripts/
│       └── seeders/
│           └── seed_ci_test.py      # Seed nhanh 1,000 records phục vụ CI runner (<5s)
└── docs/plans/
    └── 05b_github_actions_ci.md     # [BẠN ĐANG Ở ĐÂY]
```

---

## 4. Chi Tiết Cấu Hình Workflow (`.github/workflows/ci.yml`)

```yaml
name: Continuous Integration (CI) Pipeline

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  backend-test:
    name: Backend Multi-DB Tests & Code Coverage
    runs-on: ubuntu-latest

    defaults:
      run:
        working-directory: backend

    steps:
      # 1. Checkout codebase
      - name: Checkout Code
        uses: actions/checkout@v4

      # 2. Setup Astral uv with caching
      - name: Install Astral uv
        uses: astral-sh/setup-uv@v5
        with:
          enable-cache: true
          version: "latest"

      # 3. Setup Python via uv
      - name: Set up Python
        run: uv python install 3.12

      # 4. Start Multi-DB Docker Services
      - name: Launch Multi-DB Docker Services
        run: |
          docker compose up -d --wait
          docker ps

      # 5. Bootstrap Solr Schema & Fast Seed Data
      - name: Setup Solr Schema & Seed CI Data
        run: |
          uv run python scripts/infra/check_services.py
          uv run python scripts/solr/setup_solr_schema.py
          uv run python scripts/seeders/seed_all.py
          uv run python scripts/solr/sync_pg_to_solr.py

      # 6. Run Complete Pytest Suite with Coverage
      - name: Execute Pytest Suite with Coverage
        run: |
          uv run pytest --cov=app --cov-report=term-missing --cov-report=xml -v

      # 7. Upload Coverage Artifacts
      - name: Upload Test Coverage Report
        uses: actions/upload-artifact@v4
        if: always()
        with:
          name: coverage-report
          path: backend/coverage.xml
```

---

## 5. Các Bước Triển Khai Chi Tiết (Atomic Steps)

- [x] **Bước 5b.1**: Tạo thư mục `.github/workflows/` và file cấu hình `ci.yml`.
- [x] **Bước 5b.2**: Tối ưu hóa cấu hình Docker Compose và kết nối Multi-DB trên GitHub Actions runner.
- [x] **Bước 5b.3**: Cấu hình `pytest-cov` trong `pyproject.toml` để đo lường độ phủ mã nguồn (Code Coverage $>85\%$).
- [x] **Bước 5b.4**: Kiểm chứng chạy test coverage tự động với 28/28 tests passed và độ phủ đạt **85.67%**.
- [x] **Bước 5b.5**: Cập nhật `AGENTS.md` và `PROGRESS.md`.

---

## 6. Kế Hoạch Kiểm Thử & Tiêu Chuẩn Hoàn Thành (Definition of Done)

1. File `.github/workflows/ci.yml` được tạo đúng cú pháp YAML chuẩn của GitHub Actions.
2. Lệnh `uv run pytest --cov=app --cov-report=term-missing` chạy mượt mà 100% pass trên toàn bộ 28 tests.
3. Code Coverage đạt $\ge 85\%$ trên các tầng Core, Models, Schemas, Repositories, Services, Controllers.
4. Khi push code lên GitHub repo `duylw/aipowe-jobsearch`, GitHub Actions runner tự động khởi chạy và hiển thị tích xanh `Build: Passed`.
