# GET /api/v1/health

FastAPI khởi động ngay cả khi PostgreSQL chưa sẵn sàng. Mỗi yêu cầu kiểm tra kết nối bằng `SELECT 1`. Khi PostgreSQL hoạt động lại với cùng cấu hình, lần kiểm tra thành công tiếp theo trả về 200 mà không cần khởi động lại backend.

| HTTP | Phản hồi JSON |
|---|---|
| 200 | `{"backend":"ok","database":"ok"}` |
| 503 | `{"code":"DATABASE_UNAVAILABLE","message":"Không thể kết nối PostgreSQL.","details":{"backend":"ok","database":"unavailable"}}` |

HTTP 503 cho biết backend vẫn trả lời nhưng không truy vấn được PostgreSQL. Nếu backend ngừng chạy, endpoint không thể trả lời.
