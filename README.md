# Arknights: Endfield AI Team Builder

FastAPI kết nối PostgreSQL qua SQLAlchemy 2.0 và Psycopg 3. Khi khởi động, ứng dụng kiểm tra kết nối bằng `SELECT 1` và dừng nếu không truy cập được database. Migration, Health API và Next.js chưa triển khai.

## Backend FastAPI trên Windows

Dùng PowerShell 7 tại thư mục gốc dự án và Python 3.13. Lần đầu thiết lập trên máy mới, chạy các lệnh sau.

```powershell
Set-Location backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Nếu đã có môi trường ảo từ trước, chạy lại lệnh cài `requirements.txt` trong `backend`. Từ thư mục này, chạy `Set-Location ..` rồi làm theo [hướng dẫn PostgreSQL](#postgresql-trên-windows). Sau khi dịch vụ `db` báo `healthy`, chạy các lệnh sau trong **cùng phiên PowerShell** để dùng chung biến môi trường. Backend kết nối tới `127.0.0.1` qua cổng `POSTGRES_PORT` và không tự đọc file `.env`.

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Mở [Swagger UI](http://127.0.0.1:8000/docs) hoặc [OpenAPI JSON](http://127.0.0.1:8000/openapi.json). Danh sách API nghiệp vụ hiện còn trống. Nhấn Ctrl+C để dừng server.

## PostgreSQL trên Windows

Mở PowerShell 7 tại thư mục gốc dự án. Khởi động PostgreSQL trước khi chạy backend hoặc test tích hợp. Cần Git và Docker Desktop đang chạy Linux containers. Kiểm tra công cụ bằng các lệnh sau.

```powershell
git --version
docker version
docker compose version
```

Xem [cấu hình mẫu](.env.example) để biết tên biến. Mặc định, PostgreSQL 17 dùng database và tài khoản `endfield`, chỉ mở cổng `127.0.0.1:5432`. Nếu cổng đang bận, đặt `$env:POSTGRES_PORT = '5433'` trước khi chạy.

Người vận hành cung cấp mật khẩu riêng cho lần khởi tạo đầu tiên. Dùng cùng mật khẩu khi kết nối lại. Có thể nhập ẩn trong phiên PowerShell, không cần tạo file `.env` hoặc ghi giá trị vào lịch sử lệnh.

```powershell
$env:POSTGRES_PASSWORD = Read-Host 'Mật khẩu PostgreSQL cục bộ' -MaskInput
docker compose config --quiet
docker compose up -d --wait
docker compose ps
docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT 1;"'
```

Kiểm tra dịch vụ `db` có trạng thái `healthy` và câu truy vấn trả về `1`. Nếu mật khẩu trống khi tạo database lần đầu, image PostgreSQL sẽ từ chối khởi tạo. Tránh chia sẻ đầu ra cấu hình chứa giá trị bí mật.

## Dừng và chạy lại

```powershell
docker compose down
Remove-Item Env:POSTGRES_PASSWORD -ErrorAction SilentlyContinue
```

Volume `pgdata` giữ dữ liệu sau khi dừng. Thay đổi biến khởi tạo không đổi thông tin đăng nhập trong database đã có. Tránh dùng `down -v` nếu cần giữ dữ liệu.

## Tài liệu dự án

- [Đặc tả và kế hoạch v3](endfield_ai_team_builder_v3.md)
- [Xác minh nguồn dữ liệu](docs/data-source.md)
- [Quy tắc cấu trúc và quy trình](quy_tac_cau_truc_thu_muc.md)
- [Hướng dẫn cho AI](AGENTS.md)
