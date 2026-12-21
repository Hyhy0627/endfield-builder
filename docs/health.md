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
| Health kiểm tra DB thất bại | 503 / `DATABASE_UNAVAILABLE` | Giữ `{backend: "ok", database: "unavailable"}` khi DB không sẵn sàng |
| HTTPException khác, ví dụ 405 hoặc 429 | Giữ status / `HTTP_<status>` | `null`; giữ headers như `Allow`, `Retry-After` |

HTTPException 422 dùng `VALIDATION_ERROR` với `details: null`; HTTPException 500 dùng `INTERNAL_SERVER_ERROR`. Thông báo HTTPException lấy từ tên status chuẩn, không phản chiếu `exc.detail`.

Schema `ErrorResponse` được khai báo trong OpenAPI cho 404/422/500. Health giữ schema riêng cho 200/503. Client từng đọc trường mặc định `detail` của FastAPI cần chuyển sang cấu trúc mới. Client Health hiện tại không cần sửa.

Handlers áp dụng khi lỗi xảy ra trước lúc gửi response; không thể thay body đã gửi trong streaming/background task, lỗi khởi động hoặc lỗi từ proxy. Giữ `debug=False` (mặc định hiện tại) để Starlette không trả traceback debug. Không tự chuyển mọi lỗi SQLAlchemy thành 503 vì lỗi truy vấn cũng có thể là lỗi lập trình.

## Kiểm chứng hợp đồng

Từ `backend/`, chạy `python -m pytest tests/api -q` trong môi trường ảo. Kiểm tra client từ gốc repo bằng `node --test frontend/src/lib/api.test.mjs`. Để kiểm tra quá trình phục hồi 503 → 200 với PostgreSQL thật, xem [kịch bản Playwright Phase 1](../frontend/e2e/phase1-health.spec.ts).

Xem [lần kiểm thử định dạng lỗi](tien_do/update.md#kiem-thu-loi) và [tổng quan kết quả](tien_do/update.md#tong-quan) trong nhật ký.
