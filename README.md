# Arknights: Endfield AI Team Builder

FastAPI và Alembic dùng chung cấu hình PostgreSQL qua SQLAlchemy 2.0 và Psycopg 3. FastAPI có thể khởi động khi PostgreSQL chưa sẵn sàng. [Health API](docs/health.md) kiểm tra lại kết nối ở mỗi yêu cầu.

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
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Mở [Health API](http://127.0.0.1:8000/api/v1/health), [Swagger UI](http://127.0.0.1:8000/docs) hoặc [OpenAPI JSON](http://127.0.0.1:8000/openapi.json). Nhấn Ctrl+C để dừng server.

## Migration với Alembic

Chạy từ `backend` trong cùng phiên PowerShell đã cấu hình PostgreSQL. Revision gốc `3d165599b720` chỉ đánh dấu phiên bản trong `alembic_version`. FastAPI không tự chạy migration khi khởi động.

```powershell
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic history
.\.venv\Scripts\python.exe -m alembic check
```

Khi thêm bảng, cho model kế thừa `Base` từ `app.core.database` và nhập module model trong `alembic/env.py` để nạp metadata. Dùng `alembic revision --autogenerate -m "mo_ta_thay_doi"` trong môi trường ảo, kiểm tra cả hai chiều trước khi áp dụng. Không sửa revision đã áp dụng.

Test `tests/integration/test_migrations.py` cần quyền tạo schema. Test chạy nâng, hạ rồi nâng lại trong schema riêng và hoàn tác giao dịch khi đóng kết nối. Chỉ chạy `alembic downgrade base` thủ công trên DB thử nghiệm trống vì các revision sau có thể xóa dữ liệu.

## PostgreSQL trên Windows

Mở PowerShell 7 tại thư mục gốc dự án. Khởi động PostgreSQL trước khi chạy migration hoặc test tích hợp. Để kiểm tra lúc DB chưa sẵn sàng, chỉ chạy lệnh Uvicorn từ thư mục `backend` với cùng cấu hình kết nối. Cần Git và Docker Desktop đang chạy Linux containers. Kiểm tra công cụ bằng các lệnh sau.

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
- [Nhật ký thay đổi và bài học](docs/update.md)
- [Xác minh nguồn dữ liệu](docs/data-source.md)
- [Quy tắc cấu trúc và quy trình](quy_tac_cau_truc_thu_muc.md)
- [Hướng dẫn cho AI](AGENTS.md)
