# Project Progress & Context Snapshot (PROGRESS.md)

Tài liệu này lưu trữ trạng thái hiện tại, các quyết định kiến trúc quan trọng và roadmap triển khai dự án **AI-Powered High-Scale Job Aggregator & Search Platform**.

> [!TIP]
> **Cách phục hồi ngữ cảnh cho phiên làm việc mới:**
> Khi mở cửa sổ chat mới với AI Assistant, bạn chỉ cần gõ:
> *"Đọc file PROGRESS.md và tiếp tục triển khai task tiếp theo."*
> AI sẽ đọc toàn bộ snapshot này và nạp 100% ngữ cảnh ngay lập tức!

---

## 1. Trạng Thái Hiện Tại (Current State Snapshot)

- **Giai đoạn hiện tại:** Đã hoàn thành **Module 07: Modern Responsive Frontend Web UI & Search Experience**.
- **Module tạm hoãn:** **Module 06b: AI Resume Matchmaker** được đánh dấu ⏸️ **Deferred** (Sẵn sàng quay lại làm bất cứ lúc nào).
- **Module đang thực hiện:** Chuẩn bị khởi chạy **Module 08: Pytest Suite (>85%), CI/CD & Locust Load Benchmarking**.
- **Bước tiếp theo:** Viết kịch bản Locust Load Testing (`benchmarks/locustfile.py`) để chứng minh hệ thống đạt $\ge 400\text{ RPS}$ và $p95\text{ Latency} < 35\text{ms}$ dưới tải 500 người dùng đồng thời, hoàn thiện tài liệu hướng dẫn và báo cáo hiệu năng.
- **Tiến độ tổng quan:** 8/10 Modules hoàn thành (100% Tests Pass - 33/33 Pytest, Coverage 85.50%) | 10/10 Plans đã sẵn sàng.

---

## 2. Bảng Theo Dõi Tiến Độ Module (Roadmap Tracking Matrix)

| Module | Tên Module & Tài Liệu Kế Hoạch | Trạng Thái | Test Coverage | Ngày Dự Kiến |
| :---: | :--- | :---: | :---: | :---: |
| **01** | [01_infrastructure_docker.md](file:///d:/Projects/agentic-system/docs/plans/01_infrastructure_docker.md) - Docker Multi-DB Stack | 🟢 Done | Docker Healthchecks (4/4 Pass) | Ngày 1 |
| **02** | [02_database_data_modeling.md](file:///d:/Projects/agentic-system/docs/plans/02_database_data_modeling.md) - Postgres 3NF, Mongo & 50k Seeder | 🟢 Done | Pytest DB Tests (4/4 Pass) | Ngày 1 |
| **03** | [03_solr_search_engine.md](file:///d:/Projects/agentic-system/docs/plans/03_solr_search_engine.md) - Apache Solr Core & Faceted Index | 🟢 Done | Solr Latency Benchmark (6/6 Pass, p95: 23ms) | Ngày 2 |
| **04** | [04_backend_mvc_api.md](file:///d:/Projects/agentic-system/docs/plans/04_backend_mvc_api.md) - FastAPI Layered MVC Architecture | 🟢 Done | Unit & Integration Tests (25/25 Pass) | Ngày 1 - 2 |
| **05** | [05_caching_and_ingestion.md](file:///d:/Projects/agentic-system/docs/plans/05_caching_and_ingestion.md) - Redis Cache-Aside & Ingestion Pipeline | 🟢 Done | Cache & Ingestion Tests (28/28 Pass) | Ngày 2 |
| **05b** | [05b_github_actions_ci.md](file:///d:/Projects/agentic-system/docs/plans/05b_github_actions_ci.md) - GitHub Actions CI Pipeline & Multi-DB Automation | 🟢 Done | 28/28 Pass (Coverage 85.67%) | Ngày 2 |
| **06** | [06_ai_hybrid_search_rrf.md](file:///d:/Projects/agentic-system/docs/plans/06_ai_hybrid_search_rrf.md) - Two-Stage Hybrid Search (Solr BM25 + Vector RRF) | 🟢 Done | 32/32 Pass (Coverage 85.50%) | Ngày 2 |
| **06b** | [06b_ai_resume_matchmaker.md](file:///d:/Projects/agentic-system/docs/plans/06b_ai_resume_matchmaker.md) - AI Resume Matchmaker & LLM Reasoner | ⏸️ Deferred | LLM Matcher Tests (Tạm hoãn) | Ngày 2 |
| **07** | [07_frontend_web_ui.md](file:///d:/Projects/agentic-system/docs/plans/07_frontend_web_ui.md) - Modern Responsive Web UI & Search Experience | 🟢 Done | Web App Live at /ui (33/33 Tests Pass) | Ngày 3 |
| **08** | [08_testing_ci_benchmarks.md](file:///d:/Projects/agentic-system/docs/plans/08_testing_ci_benchmarks.md) - Pytest >85%, Locust Benchmarks & CI | 🟡 Ready to Start | Locust & Stress Tests | Ngày 3 |

*Ký hiệu: 🟢 Hoàn thành (Done) | 🟡 Đang làm / Sẵn sàng (Ready) | ⏸️ Tạm hoãn (Deferred) | ⚪ Chưa bắt đầu (Pending)*

*Ký hiệu: 🟢 Hoàn thành (Done) | 🟡 Đang làm (In Progress / Ready) | ⚪ Chưa bắt đầu (Pending)*

---

## 3. Quyết Định Kiến Trúc Quan Trọng (Key Architectural Decisions)

1. **Dockerized 100% Localhost:** Không phụ thuộc bất kỳ cloud service trả phí nào; toàn bộ PostgreSQL, Solr, Mongo, Redis chạy qua Docker Compose.
2. **Apache Solr Inverted Index:** Core `job_listings`, sử dụng schema có dynamic fields, multi-valued fields cho `skills`, và string fields cho faceted search (`location_facet`, `company_facet`, `experience_level`).
3. **Thuật toán Hybrid Search:** Kết hợp BM25 (Solr) và Dense Vector Similarity thông qua **Reciprocal Rank Fusion (RRF)** với hằng số $k = 60$:
   $$RRF\_Score(d) = \sum_{m \in M} \frac{1}{k + r_m(d)}$$
4. **Chiến lược Cache-Aside (Redis):** 
   - Hash key định dạng `search:hash(query+filters)`
   - Time-to-Live (TTL): 300 giây (5 phút)
   - Tự động invalidate khi có đợt ingest dữ liệu mới.
5. **Cơ chế Seeding Dữ liệu Quy mô Lớn:**
   - Script tạo **50,000 bài đăng tuyển dụng thực tế** (IT, AI, Fullstack, Frontend, Backend) được phân phối đều trên PostgreSQL, MongoDB và Solr Inverted Index.
6. **Mục tiêu Hiệu Năng (SLO / Performance Targets):**
   - Search Query p95 Latency: $< 35\text{ms}$
   - Throughput dưới tải đồng thời (Locust): $\ge 400\text{ RPS}$
   - Code Coverage toàn bộ tầng Service & Repository: $\ge 85\%$
7. **Python Package & Environment Manager (`uv`):**
   - Sử dụng **Astral `uv`** (Rust-based) thay thế hoàn toàn `pip`, `pip-tools`, `virtualenv`.
   - Quản lý dependencies qua `pyproject.toml` và `uv.lock` với tốc độ cài đặt và resolution nhanh gấp 10-100x.
   - Toàn bộ lệnh thực thi script, server, tests đều qua `uv run` (`uv run pytest`, `uv run uvicorn`).

---

## 4. Nhật Ký Thay Đổi & Checkpoint (Changelog & Milestones)

- **[2026-08-27]**: Khởi tạo repository, thiết lập `AGENTS.md`, `PROGRESS.md`, và trọn bộ 8 file kế hoạch triển khai chi tiết (`docs/plans/*.md`).
- **[2026-08-27]**: Chuẩn hóa công cụ quản lý package sang **Astral `uv`** cho toàn bộ backend, testing và CI workflows.
