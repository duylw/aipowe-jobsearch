# Module 07: Modern Responsive Frontend UI & AI Copilot

Tài liệu kế hoạch triển khai và kiểm thử chi tiết cho **Module 07: Giao Diện Web Responsive, Bộ Lọc Đa Chiều (Faceted Filter) & AI Copilot Widget**.

---

## 1. Mục Tiêu & Phạm Vi (Scope & Objectives)

* Xây dựng giao diện Web Application hiện đại, sang trọng (**Rich Aesthetics, Glassmorphism, CSS Custom Properties / Design Tokens**), tương thích hoàn hảo trên mọi thiết bị (Desktop, Tablet, Mobile).
* Xây dựng **Thanh tìm kiếm tức thì với Debounce (300ms)** và gợi ý từ khóa thông minh (Auto-suggest).
* Xây dựng **Sidebar Bộ lọc Đa chiều (Faceted Filter)**: Lọc theo địa điểm, mức lương (Range Slider), kỹ năng (Tech Chips), hình thức làm việc (Remote / Onsite).
* Hiển thị thẻ công việc sống động (**Job Card Feed**) kèm huy hiệu: Mức lương, Skills chips, Thời gian đăng, và **Huy hiệu Cache Status (HIT / MISS)** thể hiện hiệu năng.
* Xây dựng **Interactive AI Copilot Widget (Khung Chat AI & Phân tích CV)**: Người dùng có thể tìm việc bằng ngôn ngữ tự nhiên hoặc dán CV để nhận phân tích tức thì.

---

## 2. Thiết Kế Giao Diện & Bố Cục (UI/UX Layout)

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│  [Logo: ZIGExN AGGREGATOR]      [Search: "Python Senior..." 🔍]     [Theme: 🌙/☀️] │
├─────────────────────────┬────────────────────────────────────────────────────────┤
│  FACETED FILTERS        │  JOB FEED (50,000+ Available)        [Sort: Relevant ▼]│
│                         ├────────────────────────────────────────────────────────┤
│  📍 Location            │  ┌──────────────────────────────────────────────────┐  │
│  [x] Ho Chi Minh (12k)  │  │  Senior Backend Engineer (Python / Solr)         │  │
│  [ ] Tokyo (8k)         │  │  🏢 ZIGExN VeNtura • 📍 Ho Chi Minh (Hybrid)     │  │
│  [ ] Remote (15k)       │  │  💰 $2,000 - $3,500 • ⚡ Cache: HIT (2.1ms)       │  │
│                         │  │  🏷️ [Python] [FastAPI] [Solr] [Docker]           │  │
│  💼 Experience          │  │  Description: Scale search index to 50k+ jobs... │  │
│  [ ] Junior  [x] Senior │  └──────────────────────────────────────────────────┘  │
│                         │  ┌──────────────────────────────────────────────────┐  │
│  💵 Salary Range        │  │  Full-Stack AI Developer (React + LLM)           │  │
│  [$1000 ══════●═ $4000] │  │  🏢 Tech Startup Tokyo • 📍 Remote               │  │
│                         │  │  💰 $2,500 - $4,200 • ⚡ Cache: MISS (28ms)      │  │
│  🏷️ Tech Skills         │  └──────────────────────────────────────────────────┘  │
│  [Python] [React] [Solr]│  [Pagination: < 1 2 3 ... 500 >]                       │
└─────────────────────────┴────────────────────────────────────────────────────────┘
│                                                         ┌────────────────────────┐
│                                                         │ 🤖 AI COPILOT / CV FIT │
│                                                         │ "Dán CV để nhận điểm"  │
└─────────────────────────────────────────────────────────┴────────────────────────┘
```

---

## 3. Cấu Trúc File Frontend

```
frontend/
├── index.html                           # Cấu trúc HTML5 chuẩn SEO & Semantic
├── styles/
│   ├── main.css                         # Design Tokens, CSS Reset, Base Typography
│   ├── components/
│   │   ├── header.css                   # Header & Search Bar styles
│   │   ├── sidebar_filters.css          # Faceted checkboxes & Range slider
│   │   ├── job_card.css                 # Job list, badges, skeleton loaders
│   │   └── ai_copilot.css               # Floating AI Widget & Drawer modal
│   └── responsive.css                   # Media queries (Breakpoints: 768px, 1024px, 1440px)
└── scripts/
    ├── app.js                           # Master Application Controller & Init
    ├── api.js                           # Axios / Fetch client wrapper (Backend API)
    ├── components/
    │   ├── search_filter.js             # Debounce search, facets state manager
    │   ├── job_renderer.js              # DOM dynamic rendering & Skeleton loading
    │   └── ai_copilot_widget.js         # Chat UI, Resume Matcher & LLM streamer
    └── utils/
        └── debounce.js                  # Debounce helper function
```

---

## 4. Các Bước Triển Khai Chi Tiết (Atomic Steps)

- [ ] **Bước 7.1**: Xây dựng hệ thống CSS Variables (`tokens.css`) với bảng màu sang trọng (Dark Slate, Vibrant Cyan, Glassmorphism Backdrop Blur).
- [ ] **Bước 7.2**: Xây dựng `index.html` với đầy đủ Semantic Tags (`<header>`, `<aside>`, `<main>`, `<section>`).
- [ ] **Bước 7.3**: Viết `scripts/api.js` kết nối với Backend endpoints (`/api/v1/jobs/search`, `/api/v1/jobs/facets`, `/api/v1/jobs/match-resume`).
- [ ] **Bước 7.4**: Viết `scripts/components/search_filter.js` xử lý sự kiện Debounce (300ms) khi gõ phím và checkbox filters.
- [ ] **Bước 7.5**: Viết `scripts/components/job_renderer.js` render thẻ việc làm, hiển thị huy hiệu `Cache HIT / MISS` và modal chi tiết.
- [ ] **Bước 7.6**: Viết `scripts/components/ai_copilot_widget.js` tạo khung chat AI nổi (Floating Widget) hỗ trợ dán CV và tìm việc bằng ngôn ngữ tự nhiên.
- [ ] **Bước 7.7**: Kiểm thử giao diện và tương tác.

---

## 5. Kế Hoạch Kiểm Thử Toàn Diện (Testing Strategy)

### 5.1 Test Kiểm Tra Tương Thích & Responsive (Viewports)
* **Desktop (1920x1080 / 1440x900)**: Hiển thị 2 cột (Sidebar bên trái 280px, Job Feed bên phải linh hoạt).
* **Tablet (768x1024)**: Sidebar tự động chuyển thành Drawer có thể bật/tắt (Toggle Filter Button).
* **Mobile (375x812)**: Bố cục 1 cột tối ưu, các nút bấm thân thiện ngón tay (Touch targets $\ge 44\text{px}$).

### 5.2 Test Kịch Bản Tương Tác Người Dùng (E2E User Flow)
1. **Test Debounce Search**: Người dùng gõ *"Python"* $\rightarrow$ Không gửi 6 request liên tục mà chỉ gửi 1 request duy nhất sau khi dừng gõ 300ms.
2. **Test Facet Filtering**: Click chọn checkbox *“Remote”* và kéo thanh lương lên *$2000* $\rightarrow$ Danh sách cập nhật tức thì dưới 50ms (nhờ Redis Cache hoặc Solr Index).
3. **Test AI Resume Matcher**: Mở AI Widget, dán đoạn text *"3 years Python backend developer with Docker"* $\rightarrow$ Widget hiển thị loading spinner, sau đó trả về danh sách top 3 việc làm phù hợp nhất kèm giải thích chi tiết.

---

## 6. Tiêu Chuẩn Hoàn Thành (Definition of Done)

1. Giao diện tải mượt mà, không giật lag (60fps scrolling).
2. Debounce Search & Faceted Filters hoạt động trơn tru với dữ liệu thực từ Backend.
3. Huy hiệu `Cache: HIT / MISS` cập nhật trực quan trên từng kết quả.
4. AI Copilot Widget phân tích CV và trả về kết quả chính xác.
5. Cập nhật `PROGRESS.md`.
