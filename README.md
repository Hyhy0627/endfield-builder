# Arknights: Endfield AI Team Builder

> **Tuyên bố công cụ không chính thức:** Đây là công cụ cộng đồng **không chính thức**, không trực thuộc, không được tài trợ hay xác nhận bởi Gryphline, Hypergryph hoặc SKPORT. Ứng dụng **không** yêu cầu tài khoản game, mật khẩu, cookie hay token, và chỉ sử dụng dữ liệu mẫu hoặc dữ liệu đã xác minh quyền sử dụng theo [sổ xác minh nguồn dữ liệu](docs/data-source.md).

Ứng dụng web gồm **Frontend Next.js**, **Backend FastAPI** (SQLAlchemy 2.0 + Psycopg 3 + Alembic) và **PostgreSQL 17** trên Docker Compose. FastAPI có thể khởi động ngay cả khi PostgreSQL chưa sẵn sàng; [Health API](docs/health.md) kiểm tra lại kết nối ở mỗi yêu cầu.

## Yêu cầu công cụ (Windows)

Cần PowerShell (5.1 hoặc PowerShell 7), Git, Docker Desktop đang chạy **Linux containers**, Python 3.13 và Node.js 24+ (kèm npm). Kiểm tra nhanh tại thư mục gốc dự án:

```powershell
git --version
docker version
docker compose version
py -3.13 --version
node --version
npm --version
```

Xem [.env.example](.env.example) để biết danh sách biến môi trường mẫu. Không tạo hay commit bí mật vào Git.

## Dựng nhanh môi trường từ thư mục sạch (< 15 phút)

### Bước 1. Khởi động PostgreSQL 17 bằng Docker Compose

Mở PowerShell tại thư mục gốc dự án. Mặc định, PostgreSQL 17 dùng database và tài khoản `endfield`, chỉ mở cổng cục bộ `127.0.0.1:5432` (nếu cổng bận, đặt `$env:POSTGRES_PORT = '5433'` trước khi chạy).

Nhập mật khẩu riêng cho lần khởi tạo đầu tiên (nhập ẩn trong phiên PowerShell, không cần ghi file `.env` hay lưu lịch sử lệnh; dùng lại cùng mật khẩu cho các lần kết nối sau):

```powershell
$env:POSTGRES_PASSWORD = Read-Host 'Mật khẩu PostgreSQL cục bộ' -MaskInput
docker compose config --quiet
docker compose up -d --wait
docker compose ps
docker compose exec -T db psql -U endfield -d endfield -c "SELECT 1;"
```

Xác nhận dịch vụ `db` có trạng thái `healthy` và câu truy vấn trả về `1`. Nếu mật khẩu trống khi khởi tạo lần đầu, image PostgreSQL sẽ từ chối khởi tạo.

### Bước 2. Thiết lập và chạy Backend FastAPI

Chạy trong **cùng phiên PowerShell ở Bước 1** (để giữ sẵn biến `$env:POSTGRES_PASSWORD` và `$env:POSTGRES_PORT` nếu có; backend không tự đọc file `.env`):

```powershell
Set-Location backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Mở [Health API](http://127.0.0.1:8000/api/v1/health), [Swagger UI](http://127.0.0.1:8000/docs) hoặc [OpenAPI JSON](http://127.0.0.1:8000/openapi.json). Nhấn `Ctrl+C` để dừng backend.

*(Để kiểm tra hành vi khi DB tắt, chỉ cần chạy riêng lệnh `uvicorn` ở trên khi PostgreSQL đang dừng — `/api/v1/health` sẽ trả `503` an toàn theo [docs/health.md](docs/health.md).)*

### Bước 3. Thiết lập và chạy Frontend Next.js

Mở **phiên PowerShell thứ 2** tại thư mục gốc dự án. Biến `BACKEND_URL` chỉ đọc ở phía server Next.js (mặc định `http://127.0.0.1:8000`, xem [.env.example](.env.example)):

```powershell
Set-Location frontend
npm ci
node --test src/lib/api.test.mjs
npm run lint
npm run build
$env:BACKEND_URL = 'http://127.0.0.1:8000'
npm run dev
```

### Bước 4. Xác minh toàn bộ hệ thống

1. Mở [http://127.0.0.1:3000](http://127.0.0.1:3000) trên trình duyệt.
2. Kiểm tra mục **FastAPI** và **PostgreSQL** cùng hiển thị **Hoạt động**.
3. Bấm **Kiểm tra lại** để xác nhận giờ kiểm tra cập nhật mà không lỗi.

## Migration với Alembic

Chạy từ `backend` trong cùng phiên PowerShell đã cấu hình PostgreSQL. Revision gốc `3d165599b720` chỉ đánh dấu phiên bản trong `alembic_version`. FastAPI không tự chạy migration khi khởi động.

```powershell
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic history
.\.venv\Scripts\python.exe -m alembic check
```

Khi thêm bảng, cho model kế thừa `Base` từ `app.core.database` và nhập module model trong `alembic/env.py` để nạp metadata. Dùng `alembic revision --autogenerate -m "mo_ta_thay_doi"` trong môi trường ảo, kiểm tra cả hai chiều trước khi áp dụng. Không sửa revision đã áp dụng.

Test `tests/integration/test_migrations.py` cần quyền tạo schema. Test chạy nâng, hạ rồi nâng lại trong schema riêng và hoàn tác giao dịch khi đóng kết nối. Chỉ chạy `alembic downgrade base` thủ công trên DB thử nghiệm trống vì các revision sau có thể xóa dữ liệu.

## Dừng và chạy lại

```powershell
docker compose down
Remove-Item Env:POSTGRES_PASSWORD -ErrorAction SilentlyContinue
```

Volume `pgdata` giữ dữ liệu sau khi dừng. Khi chạy lại `docker compose up -d --wait` cùng mật khẩu cũ, dữ liệu đã ghi trong `pgdata` vẫn còn nguyên. Thay đổi biến khởi tạo không đổi thông tin đăng nhập trong database đã có.

### Xóa volume thử nghiệm khi cần dựng lại DB trống

Chỉ chạy lệnh sau trên môi trường thử nghiệm khi muốn xóa sạch toàn bộ dữ liệu trong volume `pgdata` và khởi tạo lại từ đầu:

```powershell
docker compose down -v
docker volume ls --filter name=a9e
```

Lệnh `-v` xóa cả named volume `pgdata`; tránh dùng lệnh này nếu cần giữ dữ liệu hiện có.

## Tài liệu dự án

- [Đặc tả và backlog v3](docs/endfield_ai_team_builder_v3.md#backlog)
- [Hợp đồng Health API và định dạng lỗi](docs/health.md)
- [Nhật ký thay đổi mã nguồn](docs/update.md)
- [Kiến thức cốt lõi cần nắm chắc](docs/learn.md)
- [Quy chuẩn học tập và nhật ký](docs/quy_tac.md)
- [Xác minh nguồn dữ liệu](docs/data-source.md)
- [Hướng dẫn cho AI](AGENTS.md)
