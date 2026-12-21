# Hướng dẫn cho AI trong Arknights: Endfield AI Team Builder

## Trước khi làm

1. Kiểm tra Git theo [quy trình bên dưới](#git). Đọc [đặc tả v3](docs/chung/endfield_ai_team_builder_v3.md), [quy tắc cấu trúc](docs/chung/quy_tac_cau_truc_thu_muc.md) và [quy chuẩn học tập, nhật ký](docs/chung/quy_tac.md).
2. Chỉ thực hiện một yêu cầu đã rõ phạm vi và tiêu chí nghiệm thu. Với chức năng trong [backlog](docs/tien_do/backlog_chuc_nang.md#cong-viec), kiểm tra phụ thuộc và các quyết định liên quan. Thiếu thông tin thì [hỏi trước](docs/chung/quy_tac_cau_truc_thu_muc.md#hoi).
3. Áp dụng [quy trình một chức năng](docs/chung/quy_tac_cau_truc_thu_muc.md#chuc-nang) trong repo. Nếu có skill `lam-mot-chuc-nang` thì dùng thêm. Khi thiếu skill, quy trình trong repo vẫn áp dụng đầy đủ.
4. Trước khi tạo file, xem thư mục đích, tìm thành phần có thể dùng lại và tra [bản đồ thư mục](docs/chung/quy_tac_cau_truc_thu_muc.md#thu-muc). Tuân thủ [chiều phụ thuộc](docs/chung/quy_tac_cau_truc_thu_muc.md#phu-thuoc). Không tự thêm thư viện, tạo thư mục cấp cao, refactor ngoài phạm vi hay sửa test cũ để đạt.

## Giới hạn bắt buộc

- Không đoán dữ liệu game, quyền sử dụng, endpoint, trọng số hoặc kết quả kiểm thử. Tuân thủ [quyết định nguồn D1](docs/data-source.md#d1). Không đưa dữ liệu game hay công thức tính điểm vào frontend.
- Thuật toán quyết định điểm và thứ hạng. AI chỉ diễn giải kết quả có căn cứ, kiểm tra đầu ra và giữ phương án hiển thị kết quả thuật toán khi AI lỗi.
- Không truy cập `.env`, khóa API, cookie, token hay mật khẩu. Không đưa bí mật vào Git, nhật ký hoặc báo cáo.
- Không đăng nhập hộ, tự động thao tác trong game, đọc bộ nhớ, inject hoặc đảo ngược endpoint riêng.

<a id="tai-lieu"></a>

## Phạm vi AI được sửa tài liệu

| Tài liệu | Quyền sửa |
|---|---|
| `AGENTS.md` và `docs/chung/` | Chỉ đọc khi làm chức năng thông thường. Chỉ sửa tài liệu chung tương ứng khi người phụ trách yêu cầu rõ. Nếu phát hiện cần đổi quy tắc, đề xuất trong báo cáo. Duyệt tạo thư mục hoặc cài skill không tự cấp quyền sửa tài liệu chung. |
| [Backlog mục 9.4](docs/tien_do/backlog_chuc_nang.md#cong-viec) | Chỉ ghi trạng thái, ngày và căn cứ của việc được giao khi đủ tiêu chí. Bổ sung mã commit đã xác minh khi có, không tạo vòng lặp commit. Thay đổi quyết định, phạm vi hoặc tiêu chí cần xác nhận riêng. |
| [Kiến thức](docs/tien_do/learn.md) và [nhật ký](docs/tien_do/update.md) | Khi code, cấu hình chạy, DB, API hoặc test thay đổi, cập nhật cả hai theo quy chuẩn. Giữ lịch sử cũ. Chỉ đọc, kiểm tra hoặc sửa riêng Markdown thì không cần ghi thêm, trừ khi được yêu cầu. |
| [README](README.md), [Health](docs/health.md), [nguồn](docs/data-source.md), [hướng dẫn nhập](data/imports/README.md) | Chỉ sửa khi nội dung tương ứng thay đổi trong phạm vi được giao. Quyết định về nguồn phải được xác nhận. |

## Kiểm chứng và giải thích

- Dùng [hướng dẫn chạy và kiểm thử](README.md). Xem diff thực tế, ghi nhận cả lỗi và kiểm tra chưa chạy. Không đánh dấu hoàn thành khi thiếu bằng chứng.
- Thực hiện [quy trình học tập và mẫu so sánh cũ với mới](docs/chung/quy_tac.md#p1-2-nguyen-tac). Giải thích luồng dữ liệu, vị trí code, lý do, đánh đổi và cách tự kiểm tra. Nếu người phát triển chưa hiểu, giải thích trước khi mở rộng.
- Khi phải ghi nhật ký, dùng [mẫu tám mục](docs/chung/quy_tac.md#p2-3-mau), áp dụng [quy định theo loại thay đổi và miền kỹ thuật](docs/chung/quy_tac.md#p2-4-loai-thay-doi). Cập nhật bảng tổng quan nếu trạng thái thay đổi đáng kể. Hoàn tất [checklist](docs/chung/quy_tac.md#p2-12-checklist) trước khi commit và báo cáo.

<a id="git"></a>

## Git cho từng chức năng

1. Trước khi làm, kiểm tra trạng thái Git và đồng bộ nhánh `develop` với `origin/develop` bằng fast-forward. Giữ nguyên thay đổi riêng của người dùng.
2. **Chỉ tự động commit và push khi có thay đổi code** (mã nguồn, cấu hình chạy, database, API, test). Khi **chỉ điều chỉnh riêng các file tài liệu (`.md`)**, **KHÔNG tự động commit và KHÔNG tự động push lên Git** — chỉ sửa tại chỗ trừ khi người phụ trách yêu cầu rõ ràng commit/push.
3. Khi chức năng code đạt tiêu chí hoàn thành và các kiểm tra liên quan đã đạt, stage thay đổi thuộc chức năng cùng mục nhật ký tương ứng. Kiểm tra diff đã stage để tránh đưa lên bí mật hoặc thay đổi ngoài phạm vi.
4. Tự động tạo commit với tiêu đề và nội dung bằng tiếng Việt có dấu, mô tả cụ thể thay đổi. Ví dụ `Thêm kiểm thử khởi động FastAPI`.
5. Tự động chạy `git push -u origin develop` trước khi báo cáo, không cần hỏi lại từng lần (áp dụng cho thay đổi code). Không tự push lên `main`, không force-push.
6. Xác minh mã commit trên `origin/develop` bằng `git ls-remote origin refs/heads/develop`. Nếu đồng bộ hoặc push thất bại, giữ nguyên công việc và báo rõ lỗi.

## Khi làm xong

Dùng [mẫu báo cáo hoàn thành](docs/chung/mau-yeu-cau-va-bao-cao.md#bao-cao), kể cả khi bị chặn. Báo cáo rồi dừng, không tự triển khai chức năng kế tiếp.
