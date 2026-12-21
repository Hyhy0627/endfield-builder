# AGENTS.md

Dự án: Arknights: Endfield AI Team Builder (web app: Next.js + FastAPI + PostgreSQL).
Đặc tả gốc: docs/ (đặc tả v3.0 và các bản vá). Quy tắc cấu trúc đầy đủ: docs/project-structure.md.

## Quy tắc bắt buộc

1. **Mỗi lần chỉ làm MỘT chức năng** đã được nêu rõ kèm tiêu chí hoàn thành. Xong thì báo cáo rồi DỪNG.
   Không tự làm chức năng kế tiếp, không refactor ngoài phạm vi, không thêm thư viện khi chưa được đồng ý.
   Thiếu yêu cầu hoặc tiêu chí hoàn thành thì hỏi, chưa làm. Dùng skill `lam-mot-chuc-nang-roi-dung`.
2. **KHÔNG ĐOÁN.** Thiếu thông tin thì hỏi hoặc dừng. Không bịa dữ liệu game (nhân vật, chỉ số, kỹ năng,
   vai trò, kích thước đội), endpoint của game, trọng số, điều khoản, hay kết quả test.
   Dữ liệu chỉ lấy từ `data/imports/` (có nguồn) hoặc `data/seed/` (dữ liệu mẫu, gắn nhãn mẫu).
3. **Kiểm tra trước khi tạo file:** xem thư mục đích, tìm file đã có, đối chiếu bản đồ thư mục bên dưới.
   Không chắc nơi đặt thì hỏi. Không tạo thư mục cấp cao mới. Không tạo file `_old`, `_copy`, `_final`, `_tmp`.
4. **Không sửa test cũ để cho đạt.** Test hỏng thì báo cáo, không che.
5. **Không động tới:** `.env`, khóa API, cookie, token, mật khẩu. Không commit bí mật.
6. **Không can thiệp vào game:** không đăng nhập hộ, không lấy cookie/token, không đọc bộ nhớ, không inject,
   không tự động thao tác, không đoán hay đảo ngược endpoint riêng.

## Bản đồ thư mục (rút gọn)

- backend/app/models: bảng SQLAlchemy | schemas: Pydantic | repositories: truy vấn DB
- backend/app/services: điều phối nghiệp vụ | api/v1: route HTTP (mỏng, không chứa logic)
- backend/app/algorithms: hàm thuần tính điểm, synergy, tối ưu
- backend/app/explanation: giải thích theo mẫu, LLM tùy chọn | importers: nhập dữ liệu | integrations/official: adapter (chưa triển khai có chủ đích)
- backend/config: weights.yaml, goals.yaml | backend/alembic: migration | backend/tests: unit, integration, api, fixtures
- frontend/src: app (route), components (theo chức năng, ui dùng chung), lib (api, hooks), types
- data/seed: dữ liệu mẫu | data/imports: dữ liệu thật đã xác minh nguồn | docs: tài liệu | scripts: script chạy tay

## Chiều phụ thuộc

api -> services -> repositories -> models; services -> algorithms, explanation, integrations; importers -> repositories.
Cấm: `algorithms/` import sqlalchemy, httpx, models, repositories, services, api. `api/` truy vấn DB hay tính điểm trực tiếp.
Frontend không chứa công thức tính điểm hay dữ liệu game nhúng cứng.

## Lệnh thường dùng (chỉnh lại nếu repo dùng lệnh khác)

- Khởi động DB: `docker compose up -d`
- Test backend: `cd backend && pytest`
- Migration: `cd backend && alembic upgrade head`
- Lint/test frontend: theo scripts trong `frontend/package.json`

## Git cho từng chức năng

1. Trước khi làm, kiểm tra trạng thái Git và đồng bộ nhánh `develop` với `origin/develop` bằng fast-forward. Giữ nguyên thay đổi riêng của người dùng.
2. Khi chức năng đạt tiêu chí hoàn thành và các kiểm tra liên quan đã đạt, chỉ stage thay đổi thuộc chức năng đó. Kiểm tra diff đã stage để tránh đưa lên bí mật hoặc thay đổi ngoài phạm vi.
3. Tự động tạo commit với tiêu đề và nội dung bằng tiếng Việt có dấu, mô tả cụ thể thay đổi. Ví dụ `Thêm kiểm thử khởi động FastAPI`.
4. Tự động chạy `git push -u origin develop` trước khi báo cáo, không cần hỏi lại từng lần. Không tự push lên `main`, không force-push.
5. Xác minh mã commit trên `origin/develop` bằng `git ls-remote origin refs/heads/develop`. Nếu đồng bộ hoặc push thất bại, giữ nguyên công việc và báo rõ lỗi.

## Khi làm xong

Báo cáo gồm: file đã tạo/sửa (đường dẫn đầy đủ), từng tiêu chí hoàn thành kèm bằng chứng, kết quả test thật
(test nào chạy, test nào bỏ qua hoặc không chạy được), điểm chưa chắc chắn, việc phát hiện nhưng không làm.
Ghi rõ nhánh, mã commit và kết quả push. Nếu chưa commit hoặc chưa push, nêu lý do.
