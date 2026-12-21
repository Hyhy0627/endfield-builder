# AGENTS.md

Dự án: Arknights: Endfield AI Team Builder (web app: Next.js + FastAPI + PostgreSQL).
Đặc tả và backlog chính ở [mục 9 của v3](docs/endfield_ai_team_builder_v3.md#backlog). Lộ trình học tập & quy chuẩn ghi nhật ký ở [docs/quy_tac.md](docs/quy_tac.md). Ghi chép kiến thức thực tế cần nắm ở [docs/learn.md](docs/learn.md); nhật ký thay đổi thực tế ở [docs/update.md](docs/update.md). Đọc quy tắc cấu trúc đầy đủ trong `quy_tac_cau_truc_thu_muc.md` tại `docs/` hoặc gốc repo tùy vị trí hiện hành.

## Quy tắc bắt buộc

1. **Mỗi lần chỉ làm MỘT chức năng** đã được nêu rõ kèm tiêu chí hoàn thành. Xong thì báo cáo rồi DỪNG.
   Không tự làm chức năng kế tiếp, không refactor ngoài phạm vi, không thêm thư viện khi chưa được đồng ý.
   Thiếu yêu cầu hoặc tiêu chí hoàn thành thì hỏi, chưa làm. Dùng skill `lam-mot-chuc-nang`.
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

## Nguyên tắc học tập và giải thích code (từ [docs/quy_tac.md — Phần I](docs/quy_tac.md#phan-1-hoc-tap))

Dự án đặt mục tiêu người phát triển làm chủ kiến thức, kiến trúc và từng thay đổi trong mã nguồn, không chỉ sao chép code do AI tạo ra.

### Quy tắc khi AI hỗ trợ viết code

- Giải thích rõ code sau khi tạo hoặc sửa, không chỉ trả về kết quả. Không giải thích kiểu "thêm thư viện để chạy được"; phải nêu rõ vấn đề thư viện giải quyết và nơi code sử dụng nó.
- Không suy đoán API, endpoint, trường dữ liệu hoặc hành vi của game.
- Không thêm abstraction, design pattern hoặc dependency khi chưa có lý do rõ ràng.
- Không thay đổi nhiều module không liên quan trong cùng một lần mà không giải thích.
- Ưu tiên thay đổi nhỏ, có thể kiểm thử và có thể hoàn tác.
- Nếu người phát triển chưa hiểu code, giải thích trước khi tiếp tục mở rộng.
- Người phát triển tự kiểm tra diff, chạy test và xác nhận kết quả.

### Nguyên tắc ranh giới kiến trúc và Hybrid AI

- **Hybrid (thuật toán + AI):** Dữ liệu đã xác minh -> Thuật toán tính toán xác định -> Kết quả có cấu trúc + điểm thành phần -> AI diễn giải bằng ngôn ngữ tự nhiên (có grounding, kiểm tra schema đầu ra và phương án fallback hiển thị kết quả thuật toán khi AI không khả dụng).
- AI không tự quyết định chỉ số, không tự tạo dữ liệu Operator và không thay đổi kết quả thuật toán. Nếu thiếu dữ liệu, phải nêu rõ giới hạn thay vì đoán.
- **Nguồn dữ liệu chính thức:** Chỉ tích hợp API chính thức và phương thức được cấp phép; ghi nhận nguồn, thời điểm đồng bộ và phiên bản; phân biệt dữ liệu thiếu, dữ liệu cũ và dữ liệu xác nhận không tồn tại.

### Quy trình 10 câu hỏi cho mỗi thay đổi

Trước khi chấp nhận một thay đổi, cần trả lời rõ:

1. **Vấn đề:** Code cũ đang thiếu hoặc gặp vấn đề gì?
2. **Kiến thức nền:** Cần hiểu khái niệm nào trước khi đọc thay đổi?
3. **Nguyên lý:** Cơ chế mới hoạt động như thế nào?
4. **Vị trí:** Những file, module, class, function hoặc component nào liên quan?
5. **So sánh:** Code trước và sau khác nhau ở điểm nào?
6. **Lý do:** Vì sao chọn cách triển khai này thay vì cách khác?
7. **Lợi ích:** Cải thiện tính đúng đắn, khả năng bảo trì, hiệu năng, bảo mật hay trải nghiệm ra sao?
8. **Đánh đổi:** Có nhược điểm, chi phí hoặc giới hạn nào?
9. **Kiểm chứng:** Dùng test, log hoặc thao tác nào để xác nhận thay đổi đúng?
10. **Tự thực hiện:** Có thể tự viết lại một phần mà không nhìn lời giải hay không?

### Mẫu ghi kiến thức khi code thay đổi

Mỗi khi code thay đổi (thêm mới, sửa đổi, tái cấu trúc hoặc thay thế), bổ sung kiến thức kỹ thuật chi tiết vào [docs/learn.md](docs/learn.md) — giải thích bản chất (không viết sơ sài kiểu tóm tắt commit) và **bắt buộc có so sánh cái cũ vs cái mới**:

```text
Kiến thức / chủ đề kỹ thuật:
Bản chất và nguyên lý hoạt động:
Kiến thức cần biết trước:
Khái niệm mới (giải thích chi tiết, không chỉ liệt kê tên):
So sánh cũ vs mới (cách cũ / hạn chế -> cách mới / cải thiện & khác biệt cốt lõi):
File và đoạn code liên quan trong dự án:
Giải thích code và luồng hoạt động:
Vì sao chọn cách này:
Lợi ích thực tế và đánh đổi / giới hạn:
Lỗi thường gặp cần tránh:
Cách kiểm thử và bài tập / câu hỏi tự kiểm tra:
```

### Nội dung cần làm rõ theo hành động với code

- **Khi thêm:** Chức năng giải quyết vấn đề gì, input/output, dependency, khả năng tái sử dụng thành phần sẵn có, test chứng minh hoạt động.
- **Khi sửa:** Hành vi cũ và mới, lý do hành vi cũ không còn phù hợp, ảnh hưởng đến API contract / DB / frontend, regression test.
- **Khi xóa:** Nơi đang sử dụng, dependency gián tiếp, dữ liệu hoặc migration liên quan, ảnh hưởng tương thích, hướng dẫn chuyển đổi nếu có.
- **Khi thay thế:** Khác biệt giữa giải pháp cũ và mới, lý do tốt hơn trong bối cảnh hiện tại, chi phí chuyển đổi, thay đổi interface/hành vi, kiểm thử tương thích.

### Quy định cập nhật [docs/learn.md](docs/learn.md) và [docs/quy_tac.md](docs/quy_tac.md)

- **[docs/learn.md](docs/learn.md) (kiến thức kỹ thuật cần nắm chắc):** Bắt buộc cập nhật **mỗi khi code thay đổi** — bổ sung kiến thức chi tiết kèm **so sánh rõ cái cũ và cái mới** (cách làm/cơ chế cũ, hạn chế của cách cũ, cách làm/cơ chế mới, khác biệt cốt lõi, lợi ích, đánh đổi và lỗi cần tránh), gắn với đường dẫn mã nguồn thật. Không viết kiểu tóm tắt commit và không chép danh sách diff chi tiết (phần diff ghi ở [docs/update.md](docs/update.md)). Không cần cập nhật khi chỉ sửa file `.md`.
- **[docs/quy_tac.md](docs/quy_tac.md) (lộ trình & quy chuẩn dài hạn):** Là tài liệu khung kiến thức (10 giai đoạn lộ trình học) và quy chuẩn nhật ký, không phải nhật ký commit. Chỉ cập nhật khi xuất hiện công nghệ/kiến thức nền mới cần bổ sung vào lộ trình, kiến trúc hoặc nguyên tắc kỹ thuật thay đổi, cần chỉnh sửa giải thích cho chính xác hơn, hoặc có bài học quan trọng từ lỗi/quyết định kỹ thuật.

### Checklist tự đánh giá học tập

- [ ] Giải thích được vấn đề mà thay đổi giải quyết.
- [ ] Hiểu các khái niệm nền tảng liên quan.
- [ ] Đọc và giải thích được code mới.
- [ ] Hiểu luồng dữ liệu và các dependency.
- [ ] Biết lý do chọn cách triển khai.
- [ ] Hiểu lợi ích và đánh đổi.
- [ ] Tự chạy được test liên quan.
- [ ] Có thể tự sửa một lỗi nhỏ trong phần vừa học.
- [ ] Không phụ thuộc vào việc AI giải thích lại toàn bộ code.

## Nhật ký thay đổi bắt buộc (theo chuẩn [docs/quy_tac.md — Phần II](docs/quy_tac.md#phan-2-nhat-ky), ghi vào [docs/update.md](docs/update.md))

- Mỗi lần thêm, sửa, xóa hoặc thay thế mã nguồn, cấu hình chạy, database, API hoặc test, cập nhật [docs/update.md](docs/update.md) (mới nhất lên trên, theo mẫu chuẩn từ [docs/quy_tac.md](docs/quy_tac.md#p2-3-mau)) trước khi commit và báo cáo. Tính nhật ký vào phạm vi công việc. Không cần ghi nhật ký khi chỉ thay đổi file tài liệu (`.md`), đọc, giải thích hoặc chạy kiểm tra mà không thay đổi code.
- Giữ nguyên lịch sử cũ trong [docs/update.md](docs/update.md), không xóa lịch sử đã ghi. **[docs/quy_tac.md](docs/quy_tac.md) là file quy chuẩn chung tĩnh — KHÔNG chỉnh sửa file này khi thực hiện chức năng thông thường.**
- Khi một mục backlog đạt đủ tiêu chí, cập nhật đúng dòng ở mục 9.4 của [v3](docs/endfield_ai_team_builder_v3.md#backlog), ghi ngày và căn cứ. Bổ sung mã commit khi đã có, không tạo vòng lặp commit chỉ để ghi mã của chính nó.
- Cập nhật bảng **Tổng quan trạng thái dự án** ngay trong [docs/update.md](docs/update.md) khi có thay đổi trạng thái đáng kể; không đánh dấu hoàn thành chỉ vì mới tạo file hoặc viết code.

### 10 nguyên tắc ghi nhật ký

1. Ghi sau khi đã xem diff thực tế, không ghi theo dự định chưa thực hiện.
2. Không ghi file đã thêm, sửa hoặc xóa nếu thay đổi đó chưa xảy ra.
3. Không tuyên bố test thành công nếu chưa chạy test và quan sát kết quả.
4. Nêu rõ đường dẫn file và thành phần bị ảnh hưởng.
5. Phân biệt thay đổi code với thay đổi dữ liệu hoặc migration.
6. Ghi riêng tác động nếu thay đổi ảnh hưởng API contract, database schema hoặc biến môi trường.
7. Nếu hoàn tác thay đổi, ghi một mục mới tham chiếu thay đổi trước; không xóa lịch sử cũ.
8. Không ghi secret, token, mật khẩu hoặc thông tin nhạy cảm vào nhật ký.
9. Mỗi mục có ngày, mã phiên bản hoặc commit nếu có (không bịa mã commit).
10. Thay đổi chưa được xác minh phải ghi rõ trạng thái **Chưa xác minh**.

### Phân loại thay đổi và mức độ ảnh hưởng

- **Loại thay đổi** (có thể kết hợp nhiều nhãn; không dùng từ "cập nhật" chung chung): `ADD`, `MODIFY`, `DELETE`, `REPLACE`, `MOVE/RENAME`, `FIX`, `REFACTOR`, `CONFIG`.
- **Mức độ ảnh hưởng:**
  - `LOW`: Thay đổi cục bộ, ít ảnh hưởng (ví dụ sửa nội dung hiển thị).
  - `MEDIUM`: Ảnh hưởng một module hoặc luồng chức năng (ví dụ thêm bộ lọc Operator).
  - `HIGH`: Ảnh hưởng nhiều module hoặc contract (ví dụ thay đổi response API).
  - `CRITICAL`: Có nguy cơ mất dữ liệu, lộ secret hoặc gián đoạn hệ thống (ví dụ migration phá hủy dữ liệu, đổi cơ chế xác thực).

### Mẫu ghi nhận một lần cập nhật trong [docs/update.md](docs/update.md)

```markdown
## [YYYY-MM-DD] — Tên ngắn của lần cập nhật

- **Phiên bản/Commit:** `vX.Y.Z` hoặc `commit-hash` hoặc `Chưa có`
- **Trạng thái:** Hoàn thành / Một phần / Chưa xác minh
- **Mức độ ảnh hưởng:** LOW / MEDIUM / HIGH / CRITICAL
- **Phạm vi:** Frontend / Backend / Database / AI / Data Integration / DevOps / Docs
- **Loại thay đổi:** ADD / MODIFY / DELETE / REPLACE / MOVE / FIX / REFACTOR / CONFIG

### 1. Mục tiêu
Vấn đề hoặc yêu cầu dẫn đến thay đổi.

### 2. Chi tiết thay đổi

| Loại | File / Thành phần | Nội dung trước | Nội dung sau |
|---|---|---|---|
| ADD | `path/to/file` | Chưa tồn tại | Mô tả thành phần mới |

Chỉ giữ những dòng thực sự phát sinh.

### 3. Tác động kỹ thuật
- Frontend:
- Backend/API:
- Database/migration:
- Thuật toán/AI:
- Nguồn dữ liệu:
- Cấu hình/deployment:
- Tương thích ngược:

Ghi `Không ảnh hưởng` nếu đã kiểm tra và xác định không có tác động.

### 4. File bị ảnh hưởng
- `path/to/file`

### 5. Kiểm thử và xác minh
- Lệnh hoặc thao tác đã chạy:
- Kết quả thực tế:
- Test pass/fail:
- Nội dung chưa kiểm chứng:

### 6. Rủi ro và lưu ý
Các rủi ro, giới hạn, yêu cầu migration hoặc thao tác cần thiết.

### 7. Tài liệu học liên quan
Tham chiếu giai đoạn tương ứng trong `docs/quy_tac.md` (ví dụ: `docs/quy_tac.md — Giai đoạn 4: FastAPI`) và mục kiến thức đã ghi trong `docs/learn.md` (nếu có).

### 8. Việc còn lại
- [ ] Công việc chưa hoàn thành
```

### Quy tắc ghi theo từng loại thay đổi

- **ADD:** Tên file/thành phần mới; trách nhiệm; input/output hoặc interface; dependency mới; cách kết nối với kiến trúc hiện tại; test mới tương ứng. Không viết chung chung kiểu "thêm file tính điểm".
- **MODIFY:** Hành vi trước; hành vi sau; lý do chỉnh sửa; ảnh hưởng đến nơi đang sử dụng; test hồi quy cần chạy.
- **DELETE:** Thành phần bị xóa; lý do xóa; cách đã xử lý nơi đang sử dụng; ảnh hưởng DB/API/dữ liệu người dùng; migration hoặc hướng dẫn chuyển đổi. Không xóa lịch sử thay đổi cũ.
- **REPLACE:** Ghi rõ cả 7 mục: `Cách cũ`, `Cách mới`, `Lý do`, `Lợi ích`, `Đánh đổi`, `Tương thích`, `Xác minh`. Không ghi `REPLACE` nếu thực tế chỉ thêm nhánh xử lý mới.
- **FIX:** Biểu hiện lỗi; điều kiện tái hiện; nguyên nhân gốc (nếu đã xác định); cách sửa; test tái hiện lỗi trước đây và xác nhận đã hết lỗi.
- **REFACTOR:** Cấu trúc trước và sau; lý do tái cấu trúc; xác nhận hành vi bên ngoài có đổi hay không; test hồi quy; lợi ích về bảo trì hoặc mở rộng.

### Quy định riêng theo miền kỹ thuật

- **Database:** Ghi tên bảng và cột ảnh hưởng; kiểu dữ liệu cũ/mới; PK/FK/unique/check constraint; index thêm/xóa; tên migration/revision; hành vi `upgrade` và `downgrade`; ảnh hưởng dữ liệu hiện có; backup hoặc kế hoạch chuyển đổi. Sửa ORM model không đồng nghĩa đã xong thay đổi DB; phải kiểm tra migration và trạng thái DB thực tế.
- **API:** Ghi HTTP method và route; request/response schema; status code quan trọng; authentication/authorization (nếu có); validation và error response; client/endpoint ảnh hưởng; OpenAPI và test liên quan. Phân biệt API nội bộ ứng dụng với API chính thức của nhà phát hành game.
- **Thuật toán:** Ghi quy tắc/tiêu chí thêm/sửa/xóa; input/output; công thức hoặc cách đánh giá thay đổi; độ phức tạp nếu thay đổi đáng kể; bộ test và trường hợp biên; tác động đến thứ hạng đội hình.
- **AI giải thích:** Ghi thay đổi về prompt/input, output schema, quy tắc grounding/validation, fallback khi AI lỗi hoặc trả dữ liệu không hợp lệ, và ảnh hưởng chi phí/độ trễ/chất lượng nếu đã đo. AI chỉ diễn giải kết quả có căn cứ.
- **Nguồn dữ liệu chính thức:** Ghi tên nguồn và tài liệu tham chiếu chính thức; endpoint/phương thức được xác nhận; cơ chế xác thực được cấp phép; trường dữ liệu lấy được; thời điểm đồng bộ; rate limit/timeout/retry; cách lưu nguồn gốc dữ liệu; trạng thái (`Đã xác minh` / `Chưa xác minh` / `Chưa triển khai`). Không ghi endpoint giả định như API chính thức.

### Checklist trước khi kết thúc một lần cập nhật

- [ ] Đã xem diff thực tế.
- [ ] Đã phân loại `ADD / MODIFY / DELETE / REPLACE / FIX / REFACTOR / CONFIG`.
- [ ] Đã ghi đúng đường dẫn file.
- [ ] Đã mô tả nội dung trước và sau.
- [ ] Đã nêu lý do thay đổi.
- [ ] Đã đánh giá tác động đến frontend, backend, API, database và dữ liệu.
- [ ] Đã kiểm tra migration nếu có thay đổi database.
- [ ] Đã chạy test liên quan hoặc ghi rõ chưa chạy.
- [ ] Đã ghi rủi ro và việc còn lại.
- [ ] Đã tham chiếu kiến thức tương ứng trong `docs/quy_tac.md`; khi có thay đổi code, đã bổ sung kiến thức chi tiết kèm so sánh cái cũ và cái mới vào `docs/learn.md`.
- [ ] Không ghi secret hoặc thông tin xác thực.

## Git cho từng chức năng

1. Trước khi làm, kiểm tra trạng thái Git và đồng bộ nhánh `develop` với `origin/develop` bằng fast-forward. Giữ nguyên thay đổi riêng của người dùng.
2. Khi chức năng đạt tiêu chí hoàn thành và các kiểm tra liên quan đã đạt, stage thay đổi thuộc chức năng cùng mục nhật ký tương ứng. Kiểm tra diff đã stage để tránh đưa lên bí mật hoặc thay đổi ngoài phạm vi.
3. Tự động tạo commit với tiêu đề và nội dung bằng tiếng Việt có dấu, mô tả cụ thể thay đổi. Ví dụ `Thêm kiểm thử khởi động FastAPI`.
4. Tự động chạy `git push -u origin develop` trước khi báo cáo, không cần hỏi lại từng lần. Không tự push lên `main`, không force-push.
5. Xác minh mã commit trên `origin/develop` bằng `git ls-remote origin refs/heads/develop`. Nếu đồng bộ hoặc push thất bại, giữ nguyên công việc và báo rõ lỗi.

## Khi làm xong

Báo cáo gồm: file đã tạo/sửa (đường dẫn đầy đủ), từng tiêu chí hoàn thành kèm bằng chứng, kết quả test thật
(test nào chạy, test nào bỏ qua hoặc không chạy được), điểm chưa chắc chắn, việc phát hiện nhưng không làm.
Ghi rõ nhánh, mã commit và kết quả push. Nếu chưa commit hoặc chưa push, nêu lý do.
