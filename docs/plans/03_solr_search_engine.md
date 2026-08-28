# Module 03: Apache Solr Search Engine Core & Inverted Indexing

Tài liệu kế hoạch triển khai và kiểm thử chi tiết cho **Module 03: Cấu Hình Apache Solr, Inverted Index & Faceted Search**.

---

## 1. Mục Tiêu & Phạm Vi (Scope & Objectives)

* Xây dựng Core `job_listings` trên **Apache Solr 9.x** với Schema được tối ưu hóa cho Full-Text Search.
* Cấu hình **Inverted Index Analyzer** (StandardTokenizer, Lowercase, Stopwords, English/Porter Stemmer) và trường đa giá trị (`multiValued`).
* Cấu hình **Faceted Search** (đếm số lượng theo địa điểm, mức kinh nghiệm, kỹ năng và khoảng lương) cho kết quả tức thì.
* Triển khai cơ chế **Relevance Boosting** (`title^3.0`, `skills^2.0`, `description^1.0`) qua DisMax/eDisMax parser.
* Viết script **Solr Sync Indexer** đồng bộ 50,000 bản ghi từ PostgreSQL sang Solr Core.

---

## 2. Thiết Kế Schema Apache Solr (Managed Schema)

### 2.1 Cấu Trúc Field Mẫu trong Solr
```json
{
  "add-field": [
    {"name": "title", "type": "text_en", "indexed": true, "stored": true},
    {"name": "description", "type": "text_en", "indexed": true, "stored": true},
    {"name": "requirements", "type": "text_en", "indexed": true, "stored": true},
    {"name": "skills", "type": "text_en", "indexed": true, "stored": true, "multiValued": true},
    {"name": "skills_facet", "type": "string", "indexed": true, "stored": true, "multiValued": true},
    {"name": "company_name", "type": "text_en", "indexed": true, "stored": true},
    {"name": "company_facet", "type": "string", "indexed": true, "stored": true},
    {"name": "location", "type": "text_en", "indexed": true, "stored": true},
    {"name": "location_facet", "type": "string", "indexed": true, "stored": true},
    {"name": "experience_level", "type": "string", "indexed": true, "stored": true},
    {"name": "min_salary", "type": "pint", "indexed": true, "stored": true},
    {"name": "max_salary", "type": "pint", "indexed": true, "stored": true},
    {"name": "is_remote", "type": "boolean", "indexed": true, "stored": true},
    {"name": "posted_at", "type": "pdate", "indexed": true, "stored": true}
  ]
}
```

### 2.2 Luồng Tìm Kiếm & Đánh Trọng Số (eDisMax Query Flow)
```
[User Query: "Python FastAPI Developer"]
                 │
                 ▼
┌────────────────────────────────────────────────────────┐
│               eDisMax Query Parser                     │
│  - qf = title^3.0 skills^2.0 description^1.0           │
│  - fq = is_remote:true AND min_salary:[1500 TO *]      │
│  - facet = true & facet.field = location_facet & skills│
└────────────────────────────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────┐
│             Apache Solr Inverted Index                 │
│  - BM25 Scoring & Lucene Postings List                 │
│  - Latency: < 20ms cho 50,000 docs                     │
└────────────────────────────────────────────────────────┘
```

---

## 3. Cấu Trúc File & Script Triển Khai

```
backend/
├── app/
│   ├── core/
│   │   └── solr.py               # Solr Client Wrapper & Query Builder
│   └── repositories/
│       └── solr_repository.py    # Repository thực thi Solr queries & Faceting
└── scripts/
    └── solr/
        ├── setup_solr_schema.py  # Script gọi Solr Schema API tạo fields
        └── sync_pg_to_solr.py    # Script batch index 50k jobs vào Solr
```

---

## 4. Các Bước Triển Khai Chi Tiết (Atomic Steps)

- [x] **Bước 3.1**: Viết `setup_solr_schema.py` gửi Schema API requests lên `http://localhost:8983/solr/job_listings/schema` để định nghĩa fields & copy fields.
- [x] **Bước 3.2**: Viết `app/core/solr.py` kết nối Solr bằng thư viện wrapper với eDisMax query builder.
- [x] **Bước 3.3**: Viết `scripts/solr/sync_pg_to_solr.py` đọc batch 2,500 jobs từ PostgreSQL và push vào Solr Inverted Index đạt đủ 50,000 docs.
- [x] **Bước 3.4**: Viết `app/repositories/solr_repository.py` hiện thực các hàm:
  - `search_jobs(query, filters, page, page_size)`
  - `get_facets(fields)`
  - `get_suggestions(prefix)`
- [x] **Bước 3.5**: Viết Unit & Integration Tests cho Solr với benchmark p95 latency < 35ms.

---

## 5. Kế Hoạch Kiểm Thử Toàn Diện (Testing Strategy)

### 5.1 Test Solr Inverted Index & Latency (`backend/tests/test_solr_search.py`)
```python
import pytest
import time
from app.core.solr import SolrClient
from app.repositories.solr_repository import SolrRepository

@pytest.fixture
def solr_repo():
    client = SolrClient(base_url="http://localhost:8983/solr/job_listings")
    return SolrRepository(client=client)

def test_solr_doc_count(solr_repo):
    count = solr_repo.get_total_doc_count()
    assert count >= 50000, f"Expected 50k documents in Solr, got {count}"

def test_fulltext_search_accuracy(solr_repo):
    # Tìm kiếm việc làm Python
    results = solr_repo.search_jobs(query="Python Backend Developer", page=1, page_size=10)
    assert len(results["docs"]) > 0, "Should return matching jobs"
    
    # Kiểm tra relevance: kết quả đầu tiên phải chứa từ khóa 'Python'
    top_doc = results["docs"][0]
    matched = ("python" in top_doc["title"].lower()) or any("python" in s.lower() for s in top_doc.get("skills", []))
    assert matched, "Top document should match search keywords"

def test_faceted_search(solr_repo):
    # Lấy phân loại theo location_facet và skills_facet
    facets = solr_repo.get_faceted_aggregation(facet_fields=["location_facet", "skills_facet"])
    assert "location_facet" in facets, "Facets must include location_facet"
    assert len(facets["location_facet"]) > 0, "Location facets should not be empty"
    print("Sample Location Facets:", facets["location_facet"])

def test_search_latency_benchmark(solr_repo):
    # Đo thời gian phản hồi của 100 queries liên tiếp
    latencies = []
    queries = ["Fullstack", "React", "AI Engineer", "PostgreSQL", "DevOps Docker"]
    for q in queries * 20:
        start = time.perf_counter()
        _ = solr_repo.search_jobs(query=q, page=1, page_size=20)
        latencies.append((time.perf_counter() - start) * 1000)
    
    p95_latency = sorted(latencies)[int(len(latencies) * 0.95)]
    print(f"Solr Search p95 Latency: {p95_latency:.2f}ms")
    assert p95_latency < 35.0, f"p95 latency ({p95_latency:.2f}ms) must be under 35ms"
```

*Lệnh thực thi:*
```bash
cd backend
uv run pytest tests/test_solr_search.py -v
```

---

## 6. Tiêu Chuẩn Hoàn Thành (Definition of Done)

1. Schema trên Solr Core `job_listings` được khởi tạo chuẩn xác.
2. 50,000 documents đã được đánh Inverted Index và có thể tìm kiếm được.
3. Faceted Search trả về đúng số lượng group theo location, skills, experience.
4. Thời gian phản hồi tìm kiếm **p95 Latency $< 35\text{ms}$**.
5. Test suite `test_solr_search.py` pass 100%.
6. Cập nhật `PROGRESS.md`.
