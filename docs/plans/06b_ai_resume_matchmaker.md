# Module 06b: AI Resume Matchmaker & LLM Recommendation Service

> [!NOTE]
> **Trạng thái:** ⏸️ **Tạm Hoãn (Deferred / Skipped)** theo yêu cầu người dùng. Kế hoạch, thiết kế và test plan đã được chuẩn bị đầy đủ 100%, sẵn sàng kích hoạt bất kỳ lúc nào khi cần quay lại triển khai tiếp.

Tài liệu kế hoạch triển khai và kiểm thử chi tiết cho **Module 06b: Dịch Vụ Phân Tích CV & Đánh Giá Độ Phù Hợp Bằng LLM (Google Gemini 1.5 Flash / Local NLP Fallback)**.

---

## 1. Mục Tiêu & Phạm Vi (Scope & Objectives)

* Xây dựng **AI Resume Matchmaker Service**:
  1. Nhận vào đoạn văn bản CV / Resume hoặc tóm tắt kinh nghiệm của ứng viên.
  2. Sử dụng Hybrid Search / Solr để lọc ra Top các vị trí tuyển dụng phù hợp nhất.
  3. Sử dụng LLM (**Google Gemini 1.5 Flash** hoặc **Local Rule-based Reasoner Fallback**) để phân tích chuyên sâu:
     * `match_score`: Điểm số phù hợp từ 0% đến 100%.
     * `matched_skills`: Các kỹ năng mà ứng viên đã đáp ứng.
     * `missing_skills`: Các kỹ năng nhà tuyển dụng yêu cầu nhưng CV còn thiếu.
     * `ai_summary`: Đoạn nhận xét phân tích điểm mạnh, điểm yếu và gợi ý học thêm.
* Cung cấp API endpoint: `POST /api/v1/jobs/match-resume`.
* Đảm bảo kiến trúc **Adapter Pattern** hỗ trợ cả Gemini API Key thật lẫn Local Fallback an toàn (0 VNĐ, không phụ thuộc mạng).

---

## 2. Thiết Kế Kiến Trúc Adapter LLM (Pluggable AI Reasoner)

```mermaid
flowchart TD
    A[User Resume Text / CV] --> B[API Controller: matchmaker.py]
    B --> C[Fetch Top Job Candidates via Hybrid Search]
    C --> D[AIMatchmakerService]
    D --> E{GEMINI_API_KEY Configured?}
    E -->|YES| F[Google Gemini 1.5 Flash API]
    E -->|NO| G[Local Heuristic NLP Reasoner]
    F --> H[Structured JSON: match_score, skills gap, ai_summary]
    G --> H
    H --> I[200 OK Matchmaker Response DTO]
```

---

## 3. Cấu Trúc File Tạo Mới

```
backend/
├── app/
│   ├── core/
│   │   └── llm.py                    # Pluggable LLM Client (Gemini 1.5 Flash + Local Fallback)
│   ├── schemas/
│   │   └── matchmaker.py             # Matchmaker Request/Response DTOs
│   ├── services/
│   │   └── ai_matchmaker_service.py  # Resume Analysis & Skills Gap Reasoner
│   └── controllers/
│       └── v1/
│           └── matchmaker.py         # POST /api/v1/jobs/match-resume
└── tests/
    ├── unit/
    │   └── test_matchmaker_service.py # Unit tests cho Resume Matching
    └── integration/
        └── test_matchmaker_api.py    # Integration tests cho API endpoint
```

---

## 4. Các Bước Triển Khai Chi Tiết (Atomic Steps)

- [ ] **Bước 6b.1**: Tạo `app/core/llm.py` tích hợp Google Gemini API (qua `google-genai` hoặc `httpx`) kèm Local Fallback Reasoner.
- [ ] **Bước 6b.2**: Định nghĩa Pydantic Schemas `ResumeMatchRequest`, `JobMatchResult`, `ResumeMatchResponse` trong `app/schemas/matchmaker.py`.
- [ ] **Bước 6b.3**: Viết `AIMatchmakerService` kết hợp Resume text, lọc Candidate jobs, và gọi LLM Adapter sinh báo cáo phân tích.
- [ ] **Bước 6b.4**: Viết Controller `app/controllers/v1/matchmaker.py` và đăng ký vào Master API Router.
- [ ] **Bước 6b.5**: Viết trọn bộ Unit Test và Integration Test kiểm thử endpoint `/api/v1/jobs/match-resume`.

---

## 5. Kế Hoạch Kiểm Thử Toàn Diện (Testing Strategy)

### 5.1 Test Phân Tích CV (`backend/tests/integration/test_matchmaker_api.py`)
```python
def test_ai_resume_matching_endpoint():
    payload = {
        "resume_text": "Senior Python Backend Developer with 4 years of experience in FastAPI, PostgreSQL, Redis, and Apache Solr. Looking for a Remote or Hybrid role.",
        "top_k": 3
    }
    response = client.post("/api/v1/jobs/match-resume", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "matches" in data
    assert len(data["matches"]) > 0
    first_match = data["matches"][0]
    assert "match_percentage" in first_match
    assert "matched_skills" in first_match
    assert "missing_skills" in first_match
    assert "ai_summary" in first_match
```

---

## 6. Tiêu Chuẩn Hoàn Thành (Definition of Done)

1. Endpoint `POST /api/v1/jobs/match-resume` phân tích chính xác văn bản CV.
2. Trả về đầy đủ điểm phù hợp (`match_percentage`), kỹ năng trùng khớp, kỹ năng còn thiếu và nhận xét AI.
3. Hoạt động trơn tru cả khi có API key (Gemini) lẫn khi chạy offline/local fallback.
4. 100% Tests pass và cập nhật `PROGRESS.md`.
