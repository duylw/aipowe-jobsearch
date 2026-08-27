# Module 06: AI Hybrid Search & Matchmaker Service

Tài liệu kế hoạch triển khai và kiểm thử chi tiết cho **Module 06: Tìm Kiếm Lai Hybrid Search (Solr BM25 + Dense Vectors qua RRF) & AI Matchmaker**.

---

## 1. Mục Tiêu & Phạm Vi (Scope & Objectives)

* Xây dựng hệ thống **Hybrid Search Engine** kết hợp:
  1. **Lexical / Keyword Search**: Apache Solr BM25 Inverted Index (chính xác từ khóa kỹ thuật, tên công nghệ).
  2. **Dense Vector Semantic Search**: Vector Embeddings biểu diễn ngữ nghĩa của mô tả công việc (hiểu được các cụm từ đồng nghĩa như "Golang" $\leftrightarrow$ "Go", "Cloud Infrastructure" $\leftrightarrow$ "AWS / Kubernetes").
  3. **Reciprocal Rank Fusion (RRF)**: Thuật toán dung hợp thứ hạng với hằng số $k = 60$.
* Xây dựng **AI Matchmaker Service** nhận vào Resume / Mô tả ứng viên, trích xuất kỹ năng và sinh lời giải thích độ phù hợp (AI Match Explanation) thông qua LLM (Claude / Gemini / Local Fallback).
* Cung cấp API endpoint `/api/v1/jobs/hybrid-search` và `/api/v1/jobs/match-resume`.

---

## 2. Thiết Kế Thuật Toán Dung Hợp Thứ Hạng (RRF Architecture)

### 2.1 Công Thức Reciprocal Rank Fusion ($k=60$)
$$RRF\_Score(d) = \sum_{m \in \{BM25, Dense\}} \frac{1}{60 + r_m(d)}$$
Trong đó:
* $r_{BM25}(d)$: Vị trí thứ hạng của bài đăng $d$ trong danh sách kết quả Solr BM25.
* $r_{Dense}(d)$: Vị trí thứ hạng của bài đăng $d$ trong danh sách Vector Semantic Similarity.

```
                  [User Natural Query / Resume Query]
                                  │
                 ┌────────────────┴────────────────┐
                 │                                 │
                 ▼                                 ▼
      ┌────────────────────┐            ┌────────────────────┐
      │  Apache Solr BM25  │            │ Dense Vector Embed │
      │   Inverted Index   │            │   Cosine Search    │
      └────────────────────┘            └────────────────────┘
                 │ (Rank List 1)                   │ (Rank List 2)
                 └────────────────┬────────────────┘
                                  │
                                  ▼
                   ┌──────────────────────────────┐
                   │  Reciprocal Rank Fusion      │
                   │  RRF Fusion Layer (k = 60)   │
                   └──────────────────────────────┘
                                  │
                                  ▼
                   ┌──────────────────────────────┐
                   │  Top-K Hybrid Ranked Results │
                   │  + AI Fit Score Explanation  │
                   └──────────────────────────────┘
```

---

## 3. Cấu Trúc File Tạo Mới

```
backend/
├── app/
│   ├── core/
│   │   └── embeddings.py             # Sentence-Transformers / Fast Local Embedder
│   ├── services/
│   │   ├── hybrid_search_service.py  # RRF Algorithm & Multi-retriever pipeline
│   │   └── ai_matchmaker_service.py  # LLM Resume Parser & Recommendation Reasoner
│   └── controllers/
│       └── v1/
│           ├── hybrid_search.py      # POST /api/v1/jobs/hybrid-search
│           └── matchmaker.py         # POST /api/v1/jobs/match-resume
└── tests/
    ├── unit/
    │   └── test_rrf_ranking.py       # Unit test toán học RRF
    └── integration/
        └── test_hybrid_search_api.py # Test Hybrid Search & Semantic matching
```

---

## 4. Các Bước Triển Khai Chi Tiết (Atomic Steps)

- [ ] **Bước 6.1**: Cấu hình `app/core/embeddings.py` nạp model embedding cục bộ gọn nhẹ (`all-MiniLM-L6-v2` hoặc vector cache).
- [ ] **Bước 6.2**: Viết hàm tính toán thuần túy `reciprocal_rank_fusion(bm25_ranks, vector_ranks, k=60)` trong `hybrid_search_service.py`.
- [ ] **Bước 6.3**: Viết `AIMatchmakerService` kết nối LLM (Gemini / Claude API với Mock Fallback) để phân tích CV và sinh `match_score` kèm giải thích lý do.
- [ ] **Bước 6.4**: Tạo endpoints Controller `/api/v1/jobs/hybrid-search` và `/api/v1/jobs/match-resume`.
- [ ] **Bước 6.5**: Viết Unit Test và Precision Verification Test.

---

## 5. Kế Hoạch Kiểm Thử Toàn Diện (Testing Strategy)

### 5.1 Unit Test Thuật Toán RRF (`backend/tests/unit/test_rrf_ranking.py`)
```python
import pytest
from app.services.hybrid_search_service import calculate_rrf_scores

def test_rrf_scoring_logic():
    bm25_list = ["job_A", "job_B", "job_C"]
    dense_list = ["job_B", "job_D", "job_A"]
    
    # Tính điểm RRF với k=60
    # job_A: 1/(60+1) + 1/(60+3) = 1/61 + 1/63 = 0.01639 + 0.01587 = 0.03226
    # job_B: 1/(60+2) + 1/(60+1) = 1/62 + 1/61 = 0.01612 + 0.01639 = 0.03251 (Cao nhất!)
    ranked = calculate_rrf_scores(bm25_list, dense_list, k=60)
    
    assert ranked[0]["id"] == "job_B", "job_B xuất hiện ở top cả 2 nguồn nên phải đứng hạng 1"
    assert ranked[1]["id"] == "job_A"
```

### 5.2 Integration Test Tìm Kiếm Ngữ Nghĩa (`backend/tests/integration/test_hybrid_search_api.py`)
```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_hybrid_search_semantic_understanding():
    payload = {
        "query": "Kubernetes container orchestration with Go microservices",
        "top_k": 5
    }
    response = client.post("/api/v1/jobs/hybrid-search", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) > 0
    
    # Kiểm tra xem kết quả có chứa các từ khóa đồng nghĩa (DevOps, Golang, Docker)
    first_result = data["results"][0]
    assert "rrf_score" in first_result
    print(f"Top 1 Hybrid Result: {first_result['title']} (RRF: {first_result['rrf_score']:.4f})")

def test_ai_resume_matching():
    resume_payload = {
        "resume_text": "I am a Full-Stack developer with 3 years of experience in React, Python FastAPI, and PostgreSQL. Looking for a Remote job.",
        "limit": 3
    }
    response = client.post("/api/v1/jobs/match-resume", json=resume_payload)
    assert response.status_code == 200
    data = response.json()
    assert "matched_jobs" in data
    assert "ai_summary" in data
    assert len(data["matched_jobs"]) <= 3
    print("AI Match Summary:", data["ai_summary"])
```

*Lệnh thực thi:*
```bash
cd backend
uv run pytest tests/unit/test_rrf_ranking.py tests/integration/test_hybrid_search_api.py -v
```

---

## 6. Tiêu Chuẩn Hoàn Thành (Definition of Done)

1. Thuật toán RRF dung hợp chính xác thứ hạng từ Solr BM25 và Vector Similarity.
2. Endpoint `/api/v1/jobs/hybrid-search` trả về kết quả chuẩn ngữ nghĩa, vượt trội so với tìm kiếm từ khóa đơn thuần.
3. AI Matchmaker phân tích được text CV và sinh đề xuất việc làm kèm điểm số `match_percentage`.
4. Test suite pass 100%. Cập nhật `PROGRESS.md`.
