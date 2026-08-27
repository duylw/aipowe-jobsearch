# Hướng Dẫn Tối Ưu Hóa & Quản Lý Ngữ Cảnh Khi Lập Trình Cùng AI Assistant (Antigravity / Claude Code)

Tài liệu này tổng hợp toàn bộ phương pháp, quy trình làm việc chuẩn (**Best Practices**) và kỹ thuật quản lý ngữ cảnh (**Context Management**) để bạn tận dụng tối đa 100% năng lực của tôi (AI Assistant) trong suốt quá trình xây dựng dự án.

---

## 1. Cơ Chế Lưu Trữ & Quản Lý Ngữ Cảnh (Context Management)

LLM hoạt động dựa trên cửa sổ ngữ cảnh (Context Window). Để không bị "trôi context" hay "quên kiến trúc" qua nhiều phiên làm việc, chúng ta sẽ áp dụng các kỹ thuật sau:

### 1.1 Tạo File Luật Dự Án (`AGENTS.md` hoặc `.agents/rules/`)
Tôi sẽ tự động đọc các file cấu hình này ở mỗi phiên làm việc. Hãy đặt các nguyên tắc bất di bất dịch vào đây:
*   **Tech Stack chuẩn:** Python (FastAPI), PostgreSQL, MongoDB, Apache Solr, Redis, React.
*   **Kiến trúc:** Bắt buộc tuân thủ Clean MVC / Layered OOP (Controller $\rightarrow$ Service $\rightarrow$ Repository $\rightarrow$ Model).
*   **Coding Standards:** Type hints đầy đủ (`Pydantic`, Python `typing`), docstrings rõ ràng, không hardcode credentials.

### 1.2 Duy trì File Nhật Ký Tiến Độ (`PROGRESS.md`)
Tạo một file `PROGRESS.md` ở root directory để lưu trạng thái hiện tại. Cấu trúc mẫu:
```markdown
# Project Progress & Context Snapshot

## 1. Trạng thái hiện tại (Current State)
- Đã hoàn thành: Ngày 1 (Docker Compose, Postgres Schema, Repository Layer)
- Đang thực hiện: Ngày 2 (Cấu hình Apache Solr Core & Data Seeding)
- Bước tiếp theo: Tích hợp Hybrid Search và Redis Cache-Aside

## 2. Quyết định Kiến trúc quan trọng (Key Architectural Decisions)
- Cổng Solr: 8983 (Core name: `job_listings`)
- Thuật toán Hybrid Search: Reciprocal Rank Fusion (RRF) với hằng số $k=60$
- Cache Strategy: Redis Cache-Aside với TTL = 300s cho search queries
```

> [!TIP]
> **Mẹo vàng khi bắt đầu phiên chat mới:**
> Nếu bạn mở phiên làm việc mới sau vài giờ hoặc ngày hôm sau, chỉ cần gõ:
> *"Đọc file PROGRESS.md và tiếp tục triển khai task tiếp theo."* 
> Tôi sẽ nạp lại 100% ngữ cảnh ngay lập tức mà không cần giải thích lại từ đầu!

---

## 2. Quy Trình Làm Việc Chuẩn (The Atomic Step Workflow)

Để đạt chất lượng code cao nhất, không bị lỗi lan truyền (Cascading Errors), hãy chia công việc thành các **bước nguyên tử (Atomic Steps)**:

```
[1. Yêu cầu Thiết kế (Design Plan)]
           │
           ▼
[2. Viết Code Từng Module (Scaffold & Code)]
           │
           ▼
[3. Giải thích Bản chất (Explain Why)]
           │
           ▼
[4. Viết Test & Kiểm chứng (Pytest & Verification)]
           │
           ▼
[5. Cập nhật PROGRESS.md & Chuyển bước tiếp theo]
```

### Chi tiết 4 Bước Tương Tác Chuẩn:

1. **Bước 1 — Lập kế hoạch trước khi code (Plan First):**
   * *Câu lệnh mẫu:* *"Tôi muốn làm module Repository cho Jobs trong PostgreSQL. Hãy lên plan cấu trúc file và các method CRUD cần thiết trước."*
2. **Bước 2 — Sinh code kèm Type Annotations:**
   * Tôi sẽ tạo file, viết code sạch, có type hints và xử lý ngoại lệ chặt chẽ.
3. **Bước 3 — Yêu cầu giải thích để phục vụ phỏng vấn (Crucial for Interview):**
   * *Câu lệnh mẫu:* *"Hãy giải thích tại sao ở đây dùng Repository Pattern mà không gọi trực tiếp SQLAlchemy trong Router? Ưu điểm khi test là gì?"*
4. **Bước 4 — Sinh Unit Test ngay sau khi xong code:**
   * *Câu lệnh mẫu:* *"Hãy viết pytest cho Service này, mock Repository và kiểm tra cả trường hợp success lẫn exception."*

---

## 3. Cách Đặt Câu Lệnh (Prompting Tips) Cho Từng Tình Huống

### 3.1 Khi gặp lỗi (Debugging & Troubleshooting)
❌ **Không nên:** *"Code bị lỗi rồi bạn ơi, sửa giúp tôi."* (AI không biết lỗi gì và ở dòng nào).
✅ **Nên làm:** 
* Cung cấp trọn vẹn đoạn **Traceback log**.
* Nêu rõ: Bạn vừa chạy lệnh gì, kết quả mong đợi là gì và lỗi thực tế nhận được là gì.
* *Ví dụ:* *"Khi chạy `pytest tests/test_job_service.py`, tôi gặp lỗi `ConnectionRefusedError: [Errno 111] Connection refused to localhost:8983`. Hãy kiểm tra xem Solr container đã ready chưa và hướng dẫn tôi khắc phục."*

### 3.2 Khi muốn tối ưu hiệu năng hoặc học kiến thức sâu
* *"Hãy phân tích câu query SQL này, chỉ số p95 đang là 150ms trên 50,000 dòng. Tôi nên đánh B-Tree Index trên những cột nào để giảm latency xuống dưới 20ms?"*
* *"Hãy so sánh cơ chế Inverted Index của Solr với Vector Index (HNSW) của Qdrant/ChromaDB. Khi nào nên dùng loại nào?"*

### 3.3 Khi luyện phỏng vấn (Mock Interview)
* *"Hãy đóng vai Tech Lead của ZIGExN VeNtura, hỏi tôi 3 câu hỏi hóc búa về kiến trúc Redis Caching và Solr Search mà chúng ta vừa xây dựng. Đánh giá câu trả lời của tôi và sửa lỗi nếu cần."*

---

## 4. Tận Dụng Các Công Cụ Sẵn Có Của AI Assistant

Trong hệ thống Antigravity / AI Agent, bạn có thể tận dụng các lệnh chuyên biệt:
*   `/grill-me`: Kích hoạt chế độ phỏng vấn phản biện để kiểm tra kiến thức của bạn về dự án.
*   `/goal`: Yêu cầu tôi thực hiện một chuỗi công việc tự động liên tục mà không dừng giữa chừng.
*   `/learn`: Ghi nhớ một thói quen hoặc quy ước viết code của bạn cho các phiên sau.

---

## 5. Checklist Bắt Đầu Dự Án (Ready to Start)

- [ ] Tạo file `PROGRESS.md` để ghi nhận roadmap 3 ngày.
- [ ] Dựng `docker-compose.yml` (PostgreSQL, Apache Solr, MongoDB, Redis).
- [ ] Khởi tạo thư mục backend `app/` theo cấu trúc MVC chuẩn.
- [ ] Viết model và repository đầu tiên.
