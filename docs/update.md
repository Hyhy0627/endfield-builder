# Nhật ký thay đổi và học hệ thống

Đọc mục mới nhất trước. Để xem hệ thống đã thay đổi thế nào, mở từng liên kết mã nguồn rồi làm bài tự kiểm tra. [Backlog v3](endfield_ai_team_builder_v3.md#backlog) ghi việc cần làm. Nhật ký này giải thích những gì đã thay đổi và cách kiểm chứng.

## [2026-12-21] — Mục 1.6: Định dạng lỗi JSON thống nhất

- **Phiên bản/Commit:** Chưa có tại thời điểm ghi; tra commit chứa mục nhật ký này.
- **Trạng thái:** Hoàn thành mục 1.6 bằng test API giả lập theo xác nhận của người phụ trách; DB thật chưa xác minh thành công.
- **Mức độ ảnh hưởng:** HIGH
- **Phạm vi:** Backend / Docs
- **Loại thay đổi:** ADD / MODIFY

### 1. Mục tiêu
Thống nhất lỗi 404, 422, 500 và DB thành `{code, message, details}`, không lộ stack trace hoặc thông tin exception trong response 500, giữ hợp đồng Health đang dùng.

### 2. Chi tiết thay đổi

| Loại | File / Thành phần | Nội dung trước | Nội dung sau |
|---|---|---|---|
| ADD | `backend/app/schemas/error.py` / ErrorResponse | Chưa có schema lỗi chung | Model ba trường; details là object/list JSON hoặc null |
| ADD | `backend/app/core/errors.py` / register_error_handlers | Chưa có xử lý lỗi tập trung | Handler HTTP, validation, SQLAlchemy và Exception; giữ status/header; không trả exception gốc |
| MODIFY | `backend/app/main.py` | Chỉ khởi tạo app và Health router | Đăng ký handler, mô tả 404/422/500 bằng ErrorResponse trong OpenAPI |
| ADD | `backend/tests/api/test_errors.py` | Chưa có test hợp đồng lỗi toàn cục | 12 ca: 404, 422 body/path/query/JSON hỏng, lỗi dependency 500/DB, HTTPException, 405/header và OpenAPI |
| MODIFY | `docs/health.md` | Chỉ mô tả Health 200/503 | Bổ sung hợp đồng lỗi, mã, details, tương thích và giới hạn handler |
| MODIFY | `docs/endfield_ai_team_builder_v3.md` | Mục 1.6 chưa đạt; Phase 1 có 5 mục | Mục 1.6 đạt bằng giả lập; Phase 1 có 6 mục; ghi giới hạn test DB |
| ADD / MODIFY | `docs/learn.md` | Tài liệu cục bộ có sẵn, chưa được Git theo dõi | Giữ nội dung cũ, thêm mục 8 về handler/schema/test và so sánh cũ–mới; đưa tài liệu vào Git |
| ADD / MODIFY | `docs/quy_tac.md` | Tài liệu cục bộ có sẵn, bảng backend/test chưa xác minh | Giữ quy chuẩn, ghi trạng thái kiểm chứng thực tế ở bảng tổng quan; đưa tài liệu vào Git |

### 3. Tác động kỹ thuật
- Frontend: không sửa code; Health 200/503 giữ nguyên body/schema/cache header, 8 test Node đạt.
- Backend/API: lỗi 404/422 mặc định và lỗi 500 chuyển sang ba trường thống nhất. 422 giữ vị trí/loại lỗi, bỏ input/ctx/message tùy chỉnh. SQLAlchemyError chưa xử lý trả 500 DATABASE_ERROR; Health vẫn trả 503 DATABASE_UNAVAILABLE. Không thêm route/request/authentication. HTTPException giữ status và headers, thông báo lấy từ tên status chuẩn. OpenAPI bổ sung schema lỗi chung.
- Database/migration: không sửa bảng, cột, model hoặc revision; không thực hiện migration thủ công.
- Thuật toán/AI và nguồn dữ liệu: không ảnh hưởng.
- Cấu hình/deployment: không thêm dependency hay biến môi trường. Debug vẫn mặc định tắt; không đọc/sửa .env hoặc thông tin xác thực.
- Tương thích ngược: client Health không đổi; client đọc `detail` mặc định của FastAPI cần chuyển sang `code/message/details`. Handler không can thiệp response đã gửi hoặc lỗi ngoài ứng dụng.

### 4. File bị ảnh hưởng
- `backend/app/schemas/error.py`
- `backend/app/core/errors.py`
- `backend/app/main.py`
- `backend/tests/api/test_errors.py`
- `docs/health.md`
- `docs/endfield_ai_team_builder_v3.md`
- `docs/learn.md`
- `docs/quy_tac.md`
- `docs/update.md` (mục nhật ký này)

### 5. Kiểm thử và xác minh
- Trước thay đổi: `pytest -q --tb=short` từ backend: 3 đạt, 3 test DB thất bại; PostgreSQL 127.0.0.1:5432 từ chối kết nối, Docker engine chưa chạy.
- Viết test trước handler: `pytest tests/api/test_errors.py -q --tb=short` báo lỗi collection do chưa có app.core.errors; sau đó mới triển khai.
- Sau thay đổi: `pytest tests/api -q --tb=short`: **15 passed**, gồm 12 test mới và 3 test cũ.
- `node --test frontend/src/lib/api.test.mjs`: **8 passed**, không fail/skip; còn cảnh báo MODULE_TYPELESS_PACKAGE_JSON có sẵn.
- `pytest -q --tb=no`: **15 passed, 3 failed**, không skip. Ba test thất bại là test_postgres_session_lifecycle, test_health_recovers_without_restarting_backend, test_upgrade_downgrade_on_empty_schema; cùng giới hạn môi trường DB trước thay đổi. Người phụ trách đã cho phép tiếp tục với giả lập và ghi nhận riêng.
- Đã xem diff và kiểm tra khoảng trắng bằng `git diff --check`. Không sửa test cũ để đạt.
- Chưa kiểm chứng: kết nối/phục hồi PostgreSQL thật, migration trên DB thật trong lần này; không chạy build/lint frontend vì không đổi mã frontend.

### 6. Rủi ro và lưu ý
Handler 500 không che traceback nếu người vận hành bật debug; không thay response đã gửi bởi streaming/background task và không xử lý lỗi khởi động/proxy. Thông báo lỗi tùy chỉnh của HTTPException được thay bằng thông báo chuẩn. Test giả lập xác nhận hợp đồng HTTP, không chứng minh DB thật hoạt động.

`docs/learn.md` và `docs/quy_tac.md` có sẵn nhưng bị quy tắc bỏ qua docs/ cục bộ che; đưa riêng hai tài liệu bắt buộc vào Git, không đổi .gitignore. Giữ nguyên thay đổi riêng trong AGENTS.md (hiện đã đổi tên skill sang lam-mot-chuc-nang), phần nhật ký có sẵn, các file bị xóa sẵn và listskill.md; không đưa chúng vào commit chức năng.

### 7. Tài liệu học liên quan
`docs/learn.md` — mục 8: Hợp đồng lỗi JSON và exception handler; `docs/quy_tac.md` — Giai đoạn 4: FastAPI, Giai đoạn 10: Docker, kiểm thử và triển khai.

### 8. Việc còn lại
- [ ] Khi môi trường PostgreSQL/Docker sẵn sàng, chạy lại 3 test tích hợp DB; chưa tuyên bố chúng đạt.
- Không triển khai chức năng tiếp theo.

## 2026-12-21 · Tích hợp backlog và cách học từ mỗi thay đổi

**Vấn đề.** Kế hoạch 12 tuần cho biết cần đạt mốc nào, nhưng chưa chỉ ra từng việc nhỏ và cách xác nhận đã làm xong. Ví dụ, trang trạng thái chạy được vẫn chưa chứng minh người mới dựng được dự án trong 15 phút.

**Thay đổi.** Mục 9 của v3 hiện chứa 100 việc, gồm 82 MVP và 18 nâng cao. Mỗi hàng có mã, phụ thuộc, file gợi ý và tiêu chí nghiệm thu. [Quy tắc cho AI](../AGENTS.md) yêu cầu viết thêm một mục vào nhật ký này khi có thay đổi và đưa vào cùng commit. Không cần tạo bản sao nhật ký cho từng Phase.

**Cách đọc một phụ thuộc.** Tìm [1.9](endfield_ai_team_builder_v3.md#phase-1) rồi lần ngược về 1.8 và 1.5. Mục 1.8 cung cấp giao diện Next.js. Mục 1.5 cung cấp dữ liệu trạng thái. Mục 1.9 ghép hai phần lại. Mục 1.10 dùng kết quả đó để kiểm tra hướng dẫn cài đặt trên máy sạch. Vì mỗi mục kiểm tra một điều khác nhau, có thể hoàn thành 1.9 trong khi 1.10 còn mở.

**Bài học về đánh giá thuật toán.** Các mục [7.4–7.6](endfield_ai_team_builder_v3.md#phase-7) cùng dùng một bộ ca để so sánh công bằng. Đây là kế hoạch học, chưa có kết quả thực nghiệm.

| Câu hỏi | Thử nghiệm | Cách đọc kết quả |
|---|---|---|
| Code có tính đúng quy tắc không? | Tính tay 3 ca trước khi viết code rồi mở rộng lên ít nhất 15 ca có đáp án kỳ vọng. | Nếu thứ hạng lệch, so sánh từng điểm R, S, C, O, P và tiêu chí phụ. |
| Thứ hạng có nhạy với trọng số không? | Giữ nguyên đội và dữ liệu, thay từng trọng số ±20% so với gốc. | Đếm số đội đổi thứ hạng. Đội hạng nhất giữ nguyên vẫn có thể che mất biến động ở hạng dưới. |
| Một thành phần đóng góp gì? | Từ cấu hình gốc, lần lượt tắt riêng S, O hoặc P. | Nếu bỏ S làm đổi đội đứng đầu, xem lại cặp hiệu ứng nào tạo chênh lệch. Một ca giữ nguyên hạng chưa đủ để kết luận S vô ích. |

**Tự kiểm tra.** Từ thư mục gốc, chạy `git log --oneline -- docs/update.md`, sau đó dùng `git show --stat <mã-commit>` để tìm các file thay đổi cùng một bài học. Với các lần chuyển đường dẫn có thể dùng `git log --follow -- docs/endfield_ai_team_builder_v3.md`.

**Kiểm chứng trong lần này.** Đối chiếu các mã với backlog gốc và lịch sử Git. Năm mục Phase 1 có bằng chứng hoàn thành. Các mục 1.1, 1.2, 1.3, 1.6 và 1.10 còn mở vì lý do ghi tại bảng Phase 1. Lần này chỉ cập nhật tài liệu và quy tắc làm việc, chưa triển khai chức năng mới.

## 2026-12-21 · Học lại Phase 1 · Từ nút “Kiểm tra lại” đến PostgreSQL

**Câu hỏi.** PostgreSQL đang tắt thì tại sao trang chủ vẫn mở được và còn biết FastAPI đang chạy?

Trước khi có Health API, FastAPI thử kết nối ngay lúc khởi động. Từ commit `a39a1f7`, [database_lifespan](../backend/app/core/database.py) chuẩn bị bộ tạo phiên truy vấn. SQLAlchemy đợi đến khi có truy vấn mới cần kết nối thực. Nhờ đó FastAPI vẫn có thể nhận yêu cầu khi database chưa sẵn sàng. Commit `a6f1e57` đưa kết quả lên trang chủ.

~~~mermaid
sequenceDiagram
    participant B as Trình duyệt
    participant N as Server Next.js
    participant F as FastAPI
    participant P as PostgreSQL
    B->>N: Bấm Kiểm tra lại
    N->>F: GET /api/v1/health
    F->>P: SELECT 1
    alt Truy vấn thành công
        P-->>F: 1
        F-->>N: 200, cả hai hoạt động
    else Lỗi kết nối database
        F-->>N: 503, backend vẫn trả lời
    end
    N-->>B: Cập nhật trạng thái và giờ kiểm tra
~~~

### Đọc mã theo thứ tự xử lý

1. [RefreshButton.tsx](../frontend/src/components/ui/RefreshButton.tsx) chạy trong trình duyệt. `router.refresh()` yêu cầu Next.js dựng lại phần dữ liệu phía server. Nút tạm bị khóa trong lúc chờ.
2. [page.tsx](../frontend/src/app/page.tsx) gọi `getHealth()` sau khi nhận yêu cầu. [api.ts](../frontend/src/lib/api.ts) đọc `BACKEND_URL` ở server, bỏ qua cache và giới hạn thời gian chờ 7 giây. Vì vậy trong tab Network của trình duyệt, bạn có thể thấy yêu cầu tới Next.js mà không thấy cuộc gọi trực tiếp tới FastAPI.
3. [main.py](../backend/app/main.py) gắn tiền tố `/api/v1` vào [route /health](../backend/app/api/v1/health.py). FastAPI cấp một phiên SQLAlchemy qua `Depends(get_session)`. Phiên này được đóng khi yêu cầu kết thúc.
4. [Service](../backend/app/services/health.py) gọi [repository](../backend/app/repositories/health.py). Repository hỏi PostgreSQL bằng `SELECT 1`. Service chuyển lỗi SQLAlchemy thành kết quả thất bại. Route chọn mã HTTP và [schema phản hồi](../backend/app/schemas/health.py).
5. [Trang chủ](../frontend/src/app/page.tsx) hiển thị trạng thái theo [hợp đồng Health API](health.md). Lần kiểm tra tiếp theo có thể thành công khi DB hoạt động trở lại. `pool_pre_ping` giúp kiểm tra kết nối cũ trước khi dùng lại.

### Tự kiểm tra từ thư mục gốc

Chạy `node --test frontend/src/lib/api.test.mjs`. Mở [các test](../frontend/src/lib/api.test.mjs) và tìm chỗ thay thế `fetch` bằng phản hồi giả lập. Dự đoán kết quả trước khi đọc từng lệnh `assert`.

| Dữ kiện | FastAPI | PostgreSQL | Vì sao |
|---|---|---|---|
| 200 đúng hợp đồng | Hoạt động | Hoạt động | Truy vấn vừa thành công. |
| 503 có mã `DATABASE_UNAVAILABLE` và đúng cấu trúc | Hoạt động | Mất kết nối | Backend trả lời được, truy vấn thất bại. |
| Lỗi mạng hoặc quá 7 giây | Mất kết nối hoặc quá hạn | Chưa xác định | Không nhận được bằng chứng về DB. |
| 503 sai cấu trúc hoặc JSON hỏng | Chưa xác định | Chưa xác định | Mã HTTP riêng lẻ không đủ để xác định thành phần lỗi. |

**Kết quả.** Đã chạy lại 8/8 test Node thành công. Node 24.19.0 cảnh báo nhận diện ES module nhưng vẫn import được TypeScript. Các test này kiểm tra cách giao diện hiểu phản hồi giả lập. Để xem cách kiểm tra với PostgreSQL thật, đọc [test phục hồi](../backend/tests/integration/test_health_recovery.py). Lần thay đổi tài liệu này không chạy lại PostgreSQL hay toàn bộ backend.

**Giới hạn.** `SELECT 1` chứng minh DB trả lời truy vấn đơn giản. Nó chưa chứng minh đã có bảng nhân vật, dữ liệu hợp lệ hay migration mới nhất. [Test Alembic](../backend/tests/integration/test_migrations.py) kiểm tra riêng việc nâng và hạ phiên bản.

## Mẫu cho lần cập nhật tiếp theo

Thêm mục mới ngay sau đoạn giới thiệu. Mỗi mục nên giúp người đọc trả lời được các câu hỏi sau.

- **Ngày, mã backlog và tên thay đổi** — Người dùng thấy gì khác trước?
- **Lý do** — Vấn đề nào khiến ta cần thay đổi?
- **Luồng xử lý** — Dữ liệu đi từ đâu, qua hàm và file nào, kết quả trả về ở đâu? Gắn liên kết tương đối đến mã nguồn.
- **Tự kiểm tra** — Dự đoán trước, chạy một lệnh hoặc thao tác an toàn, đối chiếu với kết quả mong đợi.
- **Bằng chứng và giới hạn** — Đã chạy gì, kết quả thực tế, trường hợp lỗi và phần chưa kiểm tra? Dẫn tới commit khi đã có mã.
