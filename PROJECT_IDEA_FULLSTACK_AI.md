# Architecture Blueprint: High-Scale AI-Powered Aggregator & Semantic Search Platform
**Dự án Full-Stack Web + AI-Driven Engineering (100% Local / Self-Contained Docker Stack) tối ưu cho JD ZIGExN VeNtura**

---

## 1. Tại sao Dự án này giải quyết triệt để "độ lệch" giữa CV hiện tại và JD ZIGExN?

### 1.1 Phân tích độ lệch hiện tại của CV bạn:
* **CV hiện tại của bạn**: Thiên hẳn về **AI Research / Pure ML / MLOps** (Lecture Q&A RAG, Taxi Duration Regression).
* **Kỳ vọng của ZIGExN VeNtura**:
  * Mô hình kinh doanh cốt lõi của ZIGExN (Nhật Bản): Các nền tảng **Aggregator / Marketplace / Media quy mô lớn** (việc làm, bất động sản, du lịch, so sánh giá).
  * Công việc: **Full-Stack Developer** (Front-end HTML/CSS/JS + Back-end Python/PostgreSQL/MySQL + MVC & OOP + Search Solr/Elasticsearch).
  * Điểm đặc biệt năm 2026: **"All-in on AI-driven development with Claude Code"** (phát triển phần mềm có AI Agent hỗ trợ tăng tốc độ và chất lượng code).

### 1.2 Mục tiêu của Dự án này:
Xây dựng một nền tảng **Full-Stack Aggregator Platform** (Cổng thông tin & tìm kiếm thông minh đa nguồn) chạy hoàn toàn độc lập qua Docker:
1. **Kiến trúc Web Full-Stack chuẩn mực** (MVC / Layered Architecture, OOP, RESTful API, Database Indexing, Caching).
2. **Search Engine & Data Pipeline quy mô lớn** (PostgreSQL + Apache Solr / Elasticsearch + Redis).
3. **Tính năng AI thực tế** (Hybrid Search: Solr BM25 + Vector Semantic Search, AI Matching & Personalized Recommendation).
4. **Quy trình AI-Driven Development với Claude Code / Cursor** (Chứng minh khả năng tận dụng AI coding agent để thiết kế kiến trúc, sinh test tự động và tối ưu hiệu năng).

---

## 2. Kiến trúc Hệ thống (System Architecture - 100% Local Docker Stack)

```
[Người dùng Web / Mobile Browser]
│
▼
┌────────────────────────────────────────────────────────────────────────┐
│                        FRONTEND LAYER (Responsive Web)                 │
│  - HTML5, CSS3, JavaScript / React (TypeScript)                        │
│  - Faceted Search Filters, Interactive Dashboard, Instant AI Search    │
└────────────────────────────────────────────────────────────────────────┘
│ (RESTful API / JSON)
▼
┌────────────────────────────────────────────────────────────────────────┐
│                        BACKEND API & MVC ARCHITECTURE                  │
│  - Python (FastAPI / Django REST) với Clean Layered OOP               │
│  - Controller -> Service Layer -> Repository Layer -> ORM Model        │
│  - Async Background Workers (Celery + Redis) cho Data Aggregation      │
└────────────────────────────────────────────────────────────────────────┘
│                                                  │
│ Relational & Document Storage                    │ Inverted Index Search
▼                                                  ▼
┌──────────────────────────────────────┐          ┌──────────────────────┐
│         DATABASE & CACHING           │          │    SEARCH ENGINE     │
│  - Primary DB: PostgreSQL            │          │  - Apache Solr / ES  │
│  - Raw Scraped Data: MongoDB         │          │  - Inverted Index    │
│  - Cache & Task Queue: Redis         │          │  - Faceted Filtering │
└──────────────────────────────────────┘          └──────────────────────┘
│
▼
┌────────────────────────────────────────────────────────────────────────┐
│                        AI-DRIVEN ENGINE & CLAUDE CODE                  │
│  - Hybrid Search (Solr BM25 + Dense Embeddings qua RRF Ranking)        │
│  - AI Matchmaker & Smart Summarizer (Gemini / Claude API)              │
│  - Development Workflow: Tối ưu 100% qua Claude Code & GitHub Actions  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Các Thành phần Kỹ thuật Chi tiết (Component Details)

### 3.1 Front-End (Web UI/UX & Dynamic Filtering)
*   **Giao diện người dùng**: Xây dựng UI hiện đại, chuẩn Responsive (tương thích mobile/desktop) bằng **HTML5, CSS3 (Modern Flexbox/Grid, CSS Variables)** và **JavaScript/React**.
*   **Faceted Search & Dynamic UI**: Bộ lọc tìm kiếm động đa chiều (theo mức lương, địa điểm, kỹ năng, ngành nghề) với debounce search và cập nhật DOM mượt mà không reload trang.
*   **Interactive AI Copilot Widget**: Khung chat hỗ trợ người dùng tìm kiếm bằng ngôn ngữ tự nhiên (ví dụ: *"Tìm việc Python remote tại Tokyo hoặc HCM lương trên 1500$ có văn hóa hybrid"*).

### 3.2 Back-End (MVC & Clean OOP Architecture)
*   **Ngôn ngữ & Framework**: Python (FastAPI) được tổ chức theo cấu trúc **MVC / Clean Layered Architecture**:
    *   `Controllers / Routers`: Tiếp nhận request, validate dữ liệu đầu vào (Pydantic schemas).
    *   `Services`: Xử lý business logic nghiệp vụ (tính điểm matching, logic tổng hợp tin).
    *   `Repositories`: Xử lý truy vấn CSDL độc lập, tối ưu câu lệnh SQL query và transaction.
*   **Data Ingestion & Aggregator Pipeline**: Viết worker bất đồng bộ (Celery / Background Tasks) tự động nạp dữ liệu tin tức đa nguồn, chuẩn hóa schema và đồng bộ vào MongoDB/PostgreSQL và Solr.

### 3.3 Database & Search Engine Stack (Match 100% với ZIGExN)
*   **PostgreSQL**: Thiết kế CSDL quan hệ chuẩn hóa (3NF), đánh index B-Tree, composite index cho các trường truy vấn thường xuyên.
*   **Apache Solr**: Cấu trúc inverted index phục vụ tìm kiếm toàn văn (Full-Text Search) tốc độ cao (< 20ms cho 50,000+ records) và Faceted Search.
*   **MongoDB**: Lưu trữ tài liệu không có cấu trúc cố định (Raw crawled data, dynamic metadata của bài đăng).
*   **Redis Caching**: Áp dụng Cache-Aside pattern cho các danh mục hot và kết quả tìm kiếm phổ biến, giảm 80% tải lên primary DB.

### 3.4 AI-Driven Development (Điểm nhấn với Claude Code)
*   Trong repository dự án, thể hiện tài liệu về quy trình **AI-Driven Development**:
    *   Toàn bộ hệ thống test suite (Unit test, Integration test đạt >85% coverage) được sinh và tối ưu bằng **Claude Code / Cursor Agent**.
    *   Sử dụng Claude Code để refactor mã nguồn theo chuẩn **Clean Code & SOLID principles**.
    *   Quy trình CI GitHub Actions tự động linting, kiểm tra định dạng và test pass.

---

## 4. Cách đưa Dự án này vào CV để Match Tuyệt Đối với JD

Bạn có thể thay thế dự án *NYC Taxi Duration* (vốn thuần ML cổ điển) bằng dự án này trên CV:

```markdown
AI-Powered High-Scale Job Aggregator & Search Platform | Solo Project            GitHub
Python (FastAPI), React, PostgreSQL, Apache Solr, MongoDB, Redis, Docker, Claude Code    June 2026 – Aug. 2026

• Engineered an end-to-end full-stack aggregator platform with clean MVC/OOP architecture, ingesting 
  and indexing 50,000+ job listings across multiple channels.
• Implemented a high-performance Hybrid Search Engine combining Apache Solr (BM25 full-text) and 
  vector embeddings (semantic search), reducing search latency to <35ms p95.
• Designed relational schemas in PostgreSQL with optimized B-Tree indexing, backed by Redis Cache-Aside layer 
  achieving ~400 RPS under simulated concurrent traffic.
• Built automated ingestion pipelines with async workers storing raw documents in MongoDB and syncing 
  structured fields into PostgreSQL & Solr cores.
• Practiced AI-driven development lifecycle using Claude Code for architectural scaffolding, automated 
  test generation (>85% coverage), and CI automation via GitHub Actions.
```

---

## 5. Lộ trình Triển khai Nhanh (Timeline: 3 Ngày)

| Ngày | Mục tiêu triển khai | Deliverables cụ thể |
| :--- | :--- | :--- |
| **Ngày 1** | **Hạ tầng Docker Multi-DB & Backend MVC** | File `docker-compose.yml` (Postgres, Solr, Mongo, Redis), Cấu trúc MVC FastAPI, Database Schemas, Data Seeder 50,000 records. |
| **Ngày 2** | **Apache Solr Inverted Index, Redis Cache & AI Match** | Solr Schema & Facets, Hybrid Search (Solr BM25 + Semantic), Redis Cache-Aside, AI Resume Matching API. |
| **Ngày 3** | **Frontend UI, Unit Tests (>85%) & Luyện Phỏng Vấn** | Giao diện Web Responsive với bộ lọc đa chiều & AI Chatbox, Pytest test suite (>85%), GitHub Actions CI, Mock Interview Q&A. |

---

## 6. Kết luận
Bằng việc loại bỏ các phụ thuộc Cloud và đóng gói **100% trong Docker Stack**:
* Bạn có thể **chạy và demo toàn bộ hệ thống ngay trên máy tính cá nhân (Localhost)** mà không tốn bất kỳ chi phí cloud nào.
* Đáp ứng trọn vẹn toàn bộ yêu cầu cốt lõi trong JD ZIGExN: **Full-Stack, MVC, OOP, HTML/CSS/JS, Python, PostgreSQL, MongoDB, Apache Solr, Redis, Claude Code**.
