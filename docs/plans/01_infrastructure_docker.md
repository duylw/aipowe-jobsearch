# Module 01: Infrastructure & Docker Multi-DB Stack

Tài liệu kế hoạch triển khai và kiểm thử chi tiết cho **Module 01: Hạ tầng Docker Multi-DB**.

---

## 1. Mục Tiêu & Phạm Vi (Scope & Objectives)

* Xây dựng file `docker-compose.yml` định nghĩa toàn bộ 4 dịch vụ cốt lõi: **PostgreSQL 16**, **Apache Solr 9.x**, **MongoDB 7.x**, và **Redis 7.x**.
* Cấu hình network bridge cô lập (`aggregator-network`), volume mounts bền vững (persistent data volumes) và healthcheck cho từng container.
* Tự động khởi tạo core `job_listings` trong Apache Solr khi container khởi động.
* Tạo môi trường chạy 100% self-contained trên localhost, không phụ thuộc cloud ngoài.

---

## 2. Thiết Kế Kỹ Thuật & Cấu Trúc File (Technical Design)

```
agentic-system/
├── docker-compose.yml
├── .env.example
├── .env
└── scripts/
    └── infra/
        ├── init-solr.sh             # Script bootstrap Solr core job_listings
        └── check_services.py        # Python script kiểm tra kết nối 4 database
```

### Chi tiết các dịch vụ trong `docker-compose.yml`:
1. **`postgres`**:
   - Image: `postgres:16-alpine`
   - Port: `5432:5432`
   - Environment: `POSTGRES_DB=job_aggregator`, `POSTGRES_USER=postgres`, `POSTGRES_PASSWORD=postgres`
   - Healthcheck: `pg_isready -U postgres -d job_aggregator`
2. **`solr`**:
   - Image: `solr:9.4`
   - Port: `8983:8983`
   - Command: `solr-precreate job_listings`
   - Healthcheck: `curl -f http://localhost:8983/solr/job_listings/admin/ping || exit 1`
3. **`mongodb`**:
   - Image: `mongo:7.0`
   - Port: `27017:27017`
   - Environment: `MONGO_INITDB_DATABASE=job_raw_db`
   - Healthcheck: `mongosh --eval "db.adminCommand('ping')"`
4. **`redis`**:
   - Image: `redis:7.2-alpine`
   - Port: `6379:6379`
   - Command: `redis-server --save 60 1 --loglevel warning`
   - Healthcheck: `redis-cli ping`

---

## 3. Các Bước Triển Khai Chi Tiết (Atomic Steps)

- [ ] **Bước 1.1**: Tạo file `.env.example` và `.env` lưu trữ các biến môi trường cấu hình cổng, user, password.
- [ ] **Bước 1.2**: Viết file `docker-compose.yml` với đầy đủ 4 service, volumes, network và healthchecks.
- [ ] **Bước 1.3**: Viết script `scripts/infra/check_services.py` sử dụng thư viện chuẩn Python (socket/requests) để kiểm tra trạng thái các port.
- [ ] **Bước 1.4**: Chạy `docker compose up -d` và theo dõi quá trình container spin-up.

---

## 4. Kế Hoạch Kiểm Thử Toàn Diện (Testing Strategy)

### 4.1 Lệnh Kiểm Tra Trạng Thái Container (Docker CLI)
```bash
# Khởi động toàn bộ stack
docker compose up -d

# Kiểm tra trạng thái healthcheck
docker compose ps
```
*Kỳ vọng:* Cả 4 containers đều có trạng thái `healthy` hoặc `Up`.

### 4.2 Kịch Bản Test Tự Động (`scripts/infra/check_services.py`)
```python
import socket
import urllib.request

SERVICES = {
    "PostgreSQL": ("127.0.0.1", 5432),
    "Apache Solr": ("127.0.0.1", 8983),
    "MongoDB": ("127.0.0.1", 27017),
    "Redis": ("127.0.0.1", 6379)
}

def test_tcp_ports():
    for name, (host, port) in SERVICES.items():
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3.0)
        result = sock.connect_ex((host, port))
        assert result == 0, f"FAILED: Không thể kết nối tới {name} tại {host}:{port}"
        sock.close()
        print(f"[OK] {name} listening on port {port}")

def test_solr_ping():
    url = "http://127.0.0.1:8983/solr/job_listings/admin/ping?wt=json"
    req = urllib.request.urlopen(url, timeout=5)
    assert req.status == 200, "Solr job_listings core ping FAILED"
    print("[OK] Solr Core 'job_listings' is ALIVE and healthy")

if __name__ == "__main__":
    test_tcp_ports()
    test_solr_ping()
    print("ALL INFRASTRUCTURE HEALTH CHECKS PASSED!")
```

*Lệnh thực thi:*
```bash
uv run python scripts/infra/check_services.py
```

---

## 5. Tiêu Chuẩn Hoàn Thành (Definition of Done)

1. Lệnh `docker compose ps` hiển thị 4/4 service `healthy`.
2. Truy cập `http://localhost:8983/solr/#/job_listings` mở được giao diện Solr Admin Dashboard.
3. Script `check_services.py` chạy thành công với exit code 0.
4. Cập nhật `PROGRESS.md` đánh dấu Module 01 hoàn thành.
