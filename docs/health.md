# GET /api/v1/health

FastAPI khởi động ngay cả khi PostgreSQL chưa sẵn sàng. Mỗi yêu cầu kiểm tra kết nối bằng `SELECT 1`. Khi PostgreSQL hoạt động lại với cùng cấu hình, lần kiểm tra thành công tiếp theo trả về 200 mà không cần khởi động lại backend.

| HTTP | Phản hồi JSON |
|---|---|
| 200 | `{"backend":"ok","database":"ok"}` |
| 503 | `{"code":"DATABASE_UNAVAILABLE","message":"Không thể kết nối PostgreSQL.","details":{"backend":"ok","database":"unavailable"}}` |

HTTP 503 cho biết backend vẫn trả lời nhưng không truy vấn được PostgreSQL. Nếu backend ngừng chạy, endpoint không thể trả lời.

## Định dạng lỗi chung — backlog 1.6

Các lỗi do ứng dụng xử lý trả `application/json` với đúng ba trường `code`, `message`, `details`. Client nên phân nhánh theo HTTP status và `code`, không theo câu thông báo.

| Trường hợp | HTTP / code | details |
|---|---|---|
| Không có route hoặc HTTPException 404 | 404 / `NOT_FOUND` | `null` |
| Request sai kiểu, thiếu trường hoặc JSON không hợp lệ | 422 / `VALIDATION_ERROR` | Danh sách `{loc, type}` chỉ vị trí và loại lỗi; không trả giá trị input, ctx hay thông báo validator tùy chỉnh |
| Exception chưa xử lý | 500 / `INTERNAL_SERVER_ERROR` | `null`; thông báo cố định, không có exception hay stack trace |
| SQLAlchemyError chưa được service xử lý | 500 / `DATABASE_ERROR` | `null`; không trả SQL, tham số hay thông tin kết nối |
| Health kiểm tra DB thất bại | 503 / `DATABASE_UNAVAILABLE` | Giữ `{backend: "ok", database: "unavailable"}` như trước |
| HTTPException khác, ví dụ 405 hoặc 429 | Giữ status / `HTTP_<status>` | `null`; giữ headers như `Allow`, `Retry-After` |

HTTPException 422 dùng `VALIDATION_ERROR` với `details: null`; HTTPException 500 dùng `INTERNAL_SERVER_ERROR`. Thông báo HTTPException lấy từ tên status chuẩn, không phản chiếu `exc.detail`.

Schema `ErrorResponse` được khai báo trong OpenAPI cho 404/422/500. Health giữ schema riêng cho 200/503. Không thêm route hay đổi request, xác thực, database schema hoặc biến môi trường. Client từng đọc trường mặc định `detail` của FastAPI cần chuyển sang cấu trúc mới. Client Health hiện tại không cần sửa.

Handlers áp dụng khi lỗi xảy ra trước lúc gửi response; không thể thay body đã gửi trong streaming/background task, lỗi khởi động hoặc lỗi từ proxy. Giữ `debug=False` (mặc định hiện tại) để Starlette không trả traceback debug. Không tự chuyển mọi lỗi SQLAlchemy thành 503 vì lỗi truy vấn cũng có thể là lỗi lập trình.

Kiểm chứng ngày 2026-12-21 (lúc triển khai 1.6): `pytest tests/api -q --tb=short` từ `backend/` đạt 15/15; `node --test frontend/src/lib/api.test.mjs` từ gốc đạt 8/8; khi đó 3 test DB chưa đạt do Docker engine chưa bật.

Kiểm chứng bổ sung ngày 2026-12-21 (sau khi bật Docker PostgreSQL 17 ở mục 1.3 và 1.1): toàn bộ test tích hợp DB (`test_database.py`, `test_migrations.py`, `test_health_recovery.py`, `test_postgres_compose.py`) cùng toàn bộ test API/unit backend đều đạt trên PostgreSQL thật, xác nhận Health API trả 200 khi DB sẵn sàng và tự phục hồi từ 503 về 200 không cần khởi động lại backend.
