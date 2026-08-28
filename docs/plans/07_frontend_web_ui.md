# Module 07: Modern Responsive Frontend UI & AI Search Experience

Tài liệu kế hoạch triển khai và kiểm thử chi tiết cho **Module 07: Giao Diện Web Responsive, Bộ Lọc Đa Chiều (Faceted Filter) & Trải Nghiệm Tìm Kiếm Lai AI Hybrid Search (RRF)**.

---

## 1. Mục Tiêu & Phạm Vi (Scope & Objectives)

* Xây dựng giao diện Web Application hiện đại, sang trọng (**Rich Aesthetics, Glassmorphism, CSS Custom Properties / Design Tokens**), tương thích hoàn hảo trên mọi thiết bị (Desktop, Tablet, Mobile).
* Xây dựng **Thanh tìm kiếm tức thì với Debounce (300ms)** và gợi ý từ khóa thông minh (Auto-suggest từ Solr).
* Tích hợp nút chuyển đổi **Chế độ Tìm Kiếm AI Hybrid Search (RRF $k=60$)**: Cho phép người dùng tìm kiếm bằng câu mô tả tự nhiên với điểm số ngữ nghĩa thời gian thực.
* Xây dựng **Sidebar Bộ lọc Đa chiều (Faceted Filter)**: Lọc theo địa điểm, mức lương (Range Slider), kỹ năng (Tech Chips), hình thức làm việc (Remote / Onsite), cấp bậc kinh nghiệm.
* Hiển thị danh sách việc làm sống động (**Job Card Feed**) kèm huy hiệu: Mức lương, Skills chips, Thời gian đăng, **Huy hiệu Cache Status (HIT / MISS & Latency ms)**, và **Huy hiệu RRF Hybrid Score**.
* *(Lưu ý: Tính năng AI Resume Matcher / CV Parser thuộc Module 06b đã được tạm hoãn (Deferred) và sẽ được tích hợp sau khi kích hoạt lại Module 06b)*.

---

## 2. Thiết Kế Giao Diện & Bố Cục (UI/UX Layout)

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│  [Logo: ZIGExN AGGREGATOR]      [Search: "Python Senior Developer..." 🔍]   [🌙/☀️ Theme]│
│                                 [Toggle: ⚡ Solr Index | 🤖 AI Hybrid RRF]             │
├─────────────────────────┬──────────────────────────────────────────────────────────────┤
│  FACETED FILTERS        │  JOB FEED (50,000+ Available)              [Sort: Relevant ▼]│
│                         ├──────────────────────────────────────────────────────────────┤
│  📍 Location            │  ┌────────────────────────────────────────────────────────┐  │
│  [x] Ho Chi Minh (12k)  │  │  Senior Backend Engineer (Python / Solr)               │  │
│  [ ] Tokyo (8k)         │  │  🏢 ZIGExN Ventura • 📍 Ho Chi Minh (Hybrid)           │  │
│  [ ] Remote (15k)       │  │  💰 $2,000 - $3,500 • ⚡ Cache: HIT (1.8ms)            │  │
│                         │  │  🤖 AI RRF Score: 0.0325 • 🎯 Match: 95%               │  │
│  💼 Experience          │  │  🏷️ [Python] [FastAPI] [Solr] [Docker] [Redis]         │  │
│  [ ] Junior  [x] Senior │  │  Description: Scale search index to 50k+ jobs...       │  │
│                         │  └────────────────────────────────────────────────────────┘  │
│  💵 Salary Range        │  ┌────────────────────────────────────────────────────────┐  │
│  [$1000 ══════●═ $4000] │  │  Full-Stack AI Search Engineer (FastAPI & Vectors)     │  │
│                         │  │  🏢 Tech Startup Tokyo • 📍 Remote                     │  │
│  🏷️ Tech Skills         │  │  💰 $2,500 - $4,200 • ⚡ Cache: MISS (18.4ms)          │  │
│  [Python] [React] [Solr]│  └────────────────────────────────────────────────────────┘  │
│  [Docker] [Kubernetes]  │  [Pagination: < 1 2 3 ... 500 >]                             │
└─────────────────────────┴──────────────────────────────────────────────────────────────┘
```

---

## 3. Cấu Trúc File Frontend

```
frontend/
├── index.html                           # Cấu trúc HTML5 chuẩn SEO & Semantic
├── styles/
│   ├── main.css                         # Design Tokens, CSS Reset, Base Typography
│   ├── components/
│   │   ├── header.css                   # Header, Search Bar & AI Hybrid Toggle Switch
│   │   ├── sidebar_filters.css          # Faceted checkboxes, badges & Range slider
│   │   ├── job_card.css                 # Job list, badges (Cache HIT/MISS, RRF Score), skeleton loaders
│   │   └── modal.css                    # Job Detail Modal View
│   └── responsive.css                   # Media queries (Breakpoints: 768px, 1024px, 1440px)
└── scripts/
    ├── app.js                           # Master Application Controller & Init
    ├── api.js                           # Fetch client wrapper kết nối FastAPI Backend
    ├── components/
    │   ├── search_filter.js             # Debounce search (300ms), Solr vs Hybrid toggle, Facets state
    │   ├── job_renderer.js              # DOM dynamic rendering, Cache/RRF badges & Skeleton loading
    │   └── modal_controller.js          # Modal xem chi tiết công việc 3NF
    └── utils/
        └── debounce.js                  # Debounce helper function
```

---

## 4. Các Bước Triển Khai Chi Tiết (Atomic Steps)

- [x] **Bước 7.1**: Xây dựng hệ thống CSS Variables (`tokens.css`, `main.css`) với bảng màu hiện đại (Dark Slate, Vibrant Indigo, Glassmorphism Backdrop Blur, Theme Switching).
- [x] **Bước 7.2**: Xây dựng `index.html` với đầy đủ Semantic Tags (`<header>`, `<aside>`, `<main>`, `<section>`, `<dialog>`).
- [x] **Bước 7.3**: Viết `scripts/api.js` kết nối đầy đủ các API backend (`GET /api/v1/jobs`, `GET /api/v1/jobs/facets`, `GET /api/v1/jobs/suggestions`, `POST /api/v1/jobs/hybrid-search`, `GET /api/v1/jobs/{id}`).
- [x] **Bước 7.4**: Viết `scripts/components/search_filter.js` xử lý Debounce search, Auto-complete popup, AI Hybrid Mode toggle switch, và bộ lọc Faceted checkboxes.
- [x] **Bước 7.5**: Viết `scripts/components/job_renderer.js` render danh sách việc làm kèm huy hiệu `Cache: HIT | MISS` và `AI RRF Score`.
- [x] **Bước 7.6**: Viết `scripts/components/modal_controller.js` mở modal chi tiết bài đăng với đầy đủ thông tin công ty và kỹ năng.
- [x] **Bước 7.7**: Kiểm thử Responsive trên Desktop, Tablet và Mobile, mount static web app tại endpoint `/ui`.

---

## 5. Kế Hoạch Kiểm Thử Toàn Diện (Testing Strategy)

### 5.1 Test Kiểm Tra Tương Thích & Responsive (Viewports)
* **Desktop (1920x1080 / 1440x900)**: Hiển thị 2 cột (Sidebar bên trái 280px, Job Feed bên phải linh hoạt).
* **Tablet (768x1024)**: Sidebar tự động thu gọn thành Drawer hoặc hiển thị nút bấm bật/tắt (Filter Toggle).
* **Mobile (375x812)**: Bố cục 1 cột tối ưu, touch targets $\ge 44\text{px}$, thao tác cuộn mượt mà.

### 5.2 Test Kịch Bản Tương Tác Người Dùng (E2E User Flow)
1. **Test Debounce & Auto-complete**: Người dùng gõ *"Py"* $\rightarrow$ Xuất hiện danh sách gợi ý từ Solr trong vòng $< 10\text{ms}$.
2. **Test Facet Filtering**: Click chọn checkbox *“Ho Chi Minh”* và *“Remote”* $\rightarrow$ Danh sách cập nhật tức thì với các bài đăng tương ứng.
3. **Test AI Hybrid Search Toggle**: Bật switch *"AI Hybrid Mode"* và gõ *"Cloud Infrastructure with Kubernetes and Go"* $\rightarrow$ Gọi endpoint `/api/v1/jobs/hybrid-search`, hiển thị điểm số RRF và thẻ Semantic Match tương ứng.
4. **Test Job Detail Modal**: Bấm vào 1 thẻ bài đăng $\rightarrow$ Mở popup hiển thị toàn bộ mô tả, quyền lợi và yêu cầu công việc.

---

## 6. Tiêu Chuẩn Hoàn Thành (Definition of Done)

1. Giao diện tải mượt mà, không phụ thuộc framework nặng, tải trang $< 100\text{ms}$.
2. Tích hợp đầy đủ các API Backend: Solr Search, Facets, Cache Headers, và AI Hybrid Search.
3. Responsive 100% trên mọi kích thước màn hình.
4. Cập nhật `PROGRESS.md`.
