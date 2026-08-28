# Module 06: AI Hybrid Search Engine (Solr BM25 + Dense Vectors via RRF)

Tài liệu kế hoạch triển khai và kiểm thử chi tiết cho **Module 06: Tìm Kiếm Lai Đa Phương Thức (Two-Stage Hybrid Search với Apache Solr BM25, Dense Vector Embeddings & Reciprocal Rank Fusion $k=60$)**.

---

## 1. Mục Tiêu & Phạm Vi (Scope & Objectives)

* Xây dựng hệ thống **Two-Stage Hybrid Search Engine**:
  1. **Stage 1 (Candidate Retrieval - Solr BM25)**: Lọc siêu tốc trong 50,000 bài để lấy ra Top 100 bài ứng viên tiềm năng nhất ($< 15\text{ms}$).
  2. **Stage 2 (Dense Vector Semantic Re-ranking)**: Sử dụng mô hình `all-MiniLM-L6-v2` sinh Vector Embedding cho câu truy vấn tự nhiên và so khớp độ tương đồng ngữ nghĩa Cosine Similarity với 100 bài ứng viên.
  3. **Stage 3 (Reciprocal Rank Fusion - RRF $k=60$)**: Dung hợp thứ hạng toán học giữa Lexical Rank và Semantic Rank.
* Cung cấp API endpoint: `POST /api/v1/jobs/hybrid-search`.
* Đảm bảo tính toán độc lập, không phụ thuộc vào LLM bên ngoài, có cơ chế **Safe Local Fallback** khi offline.

---

## 2. Thiết Kế Thuật Toán RRF (Rank-based Fusion)

### 2.1 Công Thức Reciprocal Rank Fusion ($k=60$)
$$RRF\_Score(d) = \sum_{m \in \{BM25, Dense\}} \frac{1}{60 + r_m(d)}$$

Trong đó:
* $r_{BM25}(d)$: Vị trí thứ hạng của bài đăng $d$ trong danh sách Solr BM25 ($1, 2, \dots, N$).
* $r_{Dense}(d)$: Vị trí thứ hạng của bài đăng $d$ trong danh sách Cosine Semantic Similarity ($1, 2, \dots, N$).

```mermaid
flowchart TD
    A[Natural Language Query] --> B[Stage 1: Solr BM25 Fast Candidate Search]
    A --> C[Stage 2: Generate Query Embedding Vector]
    B -->|Top 100 Candidates| D[Compute Cosine Similarity against Candidates]
    C --> D
    B -->|BM25 Rank List r_bm25| E[RRF Fusion Engine k = 60]
    D -->|Dense Rank List r_dense| E
    E --> F[Top-K Hybrid Ranked Search Results]
```

---

## 3. Cấu Trúc File Tạo Mới

```
backend/
├── app/
│   ├── core/
│   │   └── embeddings.py             # Sentence-Transformers / Fast Local Embedder Client
│   ├── schemas/
│   │   └── hybrid_search.py          # Request / Response DTOs for Hybrid Search
│   ├── services/
│   │   └── hybrid_search_service.py  # Two-stage Candidate Retrieval & RRF Math Fusion
│   └── controllers/
│       └── v1/
│           └── hybrid_search.py      # POST /api/v1/jobs/hybrid-search
└── tests/
    ├── unit/
    │   └── test_rrf_ranking.py       # Unit test toán học RRF
    └── integration/
        └── test_hybrid_search.py     # Integration Test gọi API Hybrid Search
```

---

## 4. Các Bước Triển Khai Chi Tiết (Atomic Steps)

- [x] **Bước 6.1**: Cài đặt `fastembed` / tạo `app/core/embeddings.py` với Singleton Embedder (`all-MiniLM-L6-v2`) lưu tại `backend/models_cache/` và Safe Offline Fallback.
- [x] **Bước 6.2**: Định nghĩa Pydantic Schemas `HybridSearchRequest` và `HybridSearchResponse` trong `app/schemas/hybrid_search.py`.
- [x] **Bước 6.3**: Viết `HybridSearchService` thực hiện luồng Two-Stage: Solr Candidate Retrieval + Vector Cosine Scoring + RRF Math Fusion ($k=60$).
- [x] **Bước 6.4**: Tạo Controller `app/controllers/v1/hybrid_search.py` và đăng ký vào Master API Router.
- [x] **Bước 6.5**: Viết trọn bộ Unit Test (`test_rrf_ranking.py`) và Integration Test (`test_hybrid_search.py`) với 32/32 tests passed 100%.

---

## 5. Kế Hoạch Kiểm Thử Toàn Diện (Testing Strategy)

### 5.1 Unit Test Thuật Toán RRF (`backend/tests/unit/test_rrf_ranking.py`)
```python
def test_rrf_scoring_logic():
    bm25_list = ["job_A", "job_B", "job_C"]
    dense_list = ["job_B", "job_D", "job_A"]
    # job_B: 1/(60+2) + 1/(60+1) = 0.03251 -> Rank 1
    # job_A: 1/(60+1) + 1/(60+3) = 0.03226 -> Rank 2
    ranked = calculate_rrf_scores(bm25_list, dense_list, k=60)
    assert ranked[0]["id"] == "job_B"
```

### 5.2 Integration Test Endpoint (`backend/tests/integration/test_hybrid_search.py`)
* Test truy vấn ngữ nghĩa phức tạp: *"Kubernetes container orchestration with Go microservices"*.
* Đảm bảo trả về các bài đăng có liên quan dù không chứa 100% từ khóa trùng khớp từng chữ.
* Đo lường độ trễ endpoint: $< 35\text{ms}$.

---

## 6. Tiêu Chuẩn Hoàn Thành (Definition of Done)

1. Thuật toán RRF dung hợp chính xác thứ hạng từ Solr BM25 và Vector Similarity.
2. Endpoint `POST /api/v1/jobs/hybrid-search` hoạt động ổn định, độ trễ $< 35\text{ms}$.
3. 100% Unit & Integration Tests pass, không ảnh hưởng các module cũ.
4. Cập nhật `PROGRESS.md`.
