# Backlog và tiến độ triển khai

Tiếp nối [kế hoạch 12 tuần](../chung/endfield_ai_team_builder_v3.md#ke-hoach). Chỉ cập nhật trạng thái và bằng chứng của công việc được giao. Thay đổi quyết định, phạm vi hoặc tiêu chí cần người phụ trách xác nhận.

<a id="backlog"></a>

### 9.1 Cách dùng backlog

**100 đầu việc** gồm **82 MVP** bắt buộc và **18 NC** nâng cao, tính cả hạ tầng B. Với 12 tuần, trung bình cần khoảng 7 mục MVP mỗi tuần. Đây là ước lượng theo số mục, không phản ánh độ khó từng việc.

| Nhóm | Tuần | MVP | NC | Mã |
|---|---|---:|---:|---|
| [Hạ tầng hỗ trợ](#phase-b) | 1–2 | 1 | 2 | B.1–B.3 |
| [Phase 1 · Nền tảng](#phase-1) | 1 | 10 | 0 | 1.1–1.10 |
| [Phase 2 · Catalog](#phase-2) | 2–3 | 23 | 0 | 2.1–2.23 |
| [Phase 3 · Roster](#phase-3) | 4 | 9 | 0 | 3.1–3.9 |
| [Phase 4 · Thuật toán](#phase-4) | 5–7 | 23 | 3 | 4.0–4.25 |
| [Phase 5 · Build và combo](#phase-5) | 8 | 0 | 6 | 5.1–5.6 |
| [Phase 6 · Giải thích](#phase-6) | 9 | 4 | 4 | 6.1–6.8 |
| [Phase 7 · Đánh giá và phát hành](#phase-7) | 10–12 | 12 | 3 | 7.1–7.15 |

1. Người phụ trách chọn **một mã**. Đối chiếu các phụ thuộc của dòng đó và [quyết định D1–D7](#quyet-dinh). Dùng mã đi kèm tiền tố B hoặc Phase để phân biệt với số mục của đặc tả.
2. Xác định phạm vi theo [mẫu giao việc](../chung/mau-yeu-cau-va-bao-cao.md#yeu-cau). Đường dẫn trong bảng là gợi ý. Đường dẫn rút gọn tính từ `backend/app/` hoặc `frontend/src/`. Riêng `tests/` và `config/` phía Python tính từ `backend/`. Các API dùng tiền tố `/api/v1`.
3. Áp dụng [quy trình một chức năng](../chung/quy_tac_cau_truc_thu_muc.md#chuc-nang) để chia phạm vi và kiểm thử.
4. Cột trạng thái dùng `[ ]` cho việc chưa nghiệm thu, kể cả khi đã có một phần mã. Chỉ đổi thành `[x]` khi đủ bằng chứng. Ghi ngày và commit đã xác minh khi có. Ghi diễn giải, kết quả kiểm tra và giới hạn trong [nhật ký thay đổi](update.md).

<a id="quyet-dinh"></a>

### 9.2 Các quyết định cần chốt

Chỉ triển khai phần phụ thuộc sau khi người phụ trách chốt quyết định tương ứng. Các ví dụ cấu hình trong đặc tả vẫn cần xác minh.

| Mã | Nội dung cần xác nhận | Công việc phụ thuộc |
|---|---|---|
| D1 | [Đã chốt ngày 2026-12-21](../data-source.md#d1) | 2.6 và 2.12 được triển khai với dữ liệu mẫu. Dữ liệu thật chờ xác nhận quyền. |
| D2 | Danh mục vai trò và loại hiệu ứng có căn cứ | 2.4, 2.6, 2.12, 4.1 và các mục từ 4.4 liên quan |
| D3 | Kích thước đội mặc định. Giá trị 4 hiện dùng để thử. | 4.1, 4.12, 4.14 |
| D4 | Cách xác định hồ sơ hiện hành, ví dụ hồ sơ mặc định hoặc header | Từ 3.1 |
| D5 | Ai được nhập dữ liệu và bằng cách nào. CLI là đề xuất đang chờ duyệt. | 2.11 |
| D6 | Danh sách mục tiêu và yêu cầu vai trò của từng mục tiêu | 4.1, 4.23 |
| D7 | Chờ người phụ trách xác nhận [quy tắc chọn phiên bản mặc định](../chung/endfield_ai_team_builder_v3.md#chon-phien-ban). | 2.13 |

**Đã chốt và triển khai.** FastAPI kết nối khi cần, bật `pool_pre_ping`. [Health API](../health.md) vẫn phản hồi 503 khi PostgreSQL chưa sẵn sàng và tự phục hồi. Next.js gọi FastAPI từ server. Test frontend dùng Node.js tích hợp tại `frontend/src/lib/api.test.mjs`.

**Đã chốt về đánh giá.** Các mục 7.4, 7.5 và 7.6 thuộc MVP. Dùng chung bộ ca kiểm thử, lưu kết quả gốc trước khi thay trọng số hoặc tắt một thành phần. Xem [mục 7.2](../chung/endfield_ai_team_builder_v3.md#danh-gia-thuc-nghiem).

### 9.3 Thứ tự và phân công

- Luồng chính đi từ nền tảng đến schema, nhập dữ liệu, catalog theo phiên bản, roster, thuật toán, giải thích và đánh giá. Phụ thuộc ở từng dòng quyết định khi nào có thể bắt đầu.
- Từ tuần 2, chuẩn bị D2, D3, D6 và phác thảo 4.0. Hoàn tất 4.0 sau khi có 2.12 và trước khi lập trình thuật toán.
- Nếu người phụ trách chia việc, có thể làm giao diện 2.20–2.23 cùng importer 2.7–2.11 khi đã có các API tương ứng. Các điểm 4.6–4.10 có thể chia sau khi có kiểu dữ liệu, vai trò và ma trận mà từng mục cần.
- Khi thiếu thời gian, cắt theo thứ tự Phase 5, 6.5–6.8, 7.12–7.14. Giữ các mục MVP, đặc biệt 1.2, 2.8, 4.0, 4.15, 4.18 và 7.9.

<a id="cong-viec"></a>

### 9.4 Danh sách công việc và tiêu chí nghiệm thu

<a id="phase-b"></a>

#### Hạ tầng hỗ trợ

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [x] 2026-12-21<br>Script đạt trên repo, 5/5 test thư mục mẫu, 32/32 test backend | B.1 | MVP | **Script kiểm tra cấu trúc**<br>`scripts/check_structure.py` | 1.1 | Báo lỗi với file `_old/_copy/_final`, `.env` bị theo dõi bởi Git, và import cấm trong algorithms/. Có test bằng thư mục mẫu. |
| [ ] | B.2 | NC | **Hợp đồng import bằng import-linter**<br>`cấu hình import-linter (backend)` | 1.4 | Lệnh chạy báo vi phạm nếu algorithms/ import sqlalchemy, httpx, models, repositories, services hoặc api. |
| [ ] | B.3 | NC | **Pre-commit**<br>`.pre-commit-config.yaml` | B.1 | Commit bị chặn khi script cấu trúc hoặc lint lỗi. |

<a id="phase-1"></a>

#### Phase 1 · Nền tảng

**Đối chiếu ngày 2026-12-21.** Đã nghiệm thu 10/10 mục Phase 1 và 5/5 ca Playwright trên môi trường cô lập. Xem [bằng chứng kiểm thử](update.md#tong-quan).

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [x] 2026-12-21<br>Git sạch + check-ignore .env + 3/3 test | 1.1 | MVP | **Khởi tạo Git và khung repo**<br>`.gitignore, .env.example, khung thư mục (mục 3.2), AGENTS.md, tests/unit/test_repo_setup.py` | không | Git sạch sau khi hoàn tất, có AGENTS.md ở gốc và `git check-ignore --no-index .env` xác nhận quy tắc bỏ qua mà không tạo file bí mật. |
| [x] 2026-12-21<br>Đã chốt D1 bởi người phụ trách | 1.2 | MVP | **Bảng xác minh nguồn dữ liệu (người làm, không giao AI điền kết luận)**<br>`docs/data-source.md` | không | Có ít nhất một nguồn được kiểm tra, ghi ngày, trích điều khoản, quyết định dùng/chờ/loại. Chốt D1. |
| [x] 2026-12-21<br>pgdata giữ dữ liệu + 3 test mới + 3/3 test DB | 1.3 | MVP | **PostgreSQL qua Docker Compose**<br>`docker-compose.yml, .env.example, README.md, tests/integration/test_postgres_compose.py` | 1.1 | `docker compose up -d` chạy, kết nối qua biến môi trường, kiểm chứng dữ liệu được giữ sau khi dừng và chạy lại, có hướng dẫn xóa volume thử nghiệm khi cần. |
| [x] 2026-12-21<br>665ebb4, a39a1f7 | 1.4 | MVP | **Khung FastAPI và cấu hình**<br>`backend/app/main.py, core/database.py, backend/requirements.txt` | 1.1 | Uvicorn chạy, /docs mở được. Kết nối DB lười (không kết nối khi khởi động), pool_pre_ping bật. Cấu hình đọc từ biến môi trường. |
| [x] 2026-12-21<br>a39a1f7 | 1.5 | MVP | **Health API (đã chốt phương án 503)**<br>`api/v1/health.py, schemas/health.py, tests/api/test_health.py` | 1.3, 1.4 | GET /api/v1/health trả 200 khi SELECT 1 thành công. 503 kèm trạng thái backend và database khi lỗi. Không có stack trace. Tự hồi phục khi DB bật lại (test bằng giả lập lỗi). |
| [x] 2026-12-21<br>12 test mới đạt, tổng API 15/15. [Lần đầu](update.md#kiem-thu-loi) chưa kết nối được PostgreSQL. [Lần xác minh sau](update.md#tong-quan) đạt 6/6 test tích hợp DB. | 1.6 | MVP | **Định dạng lỗi JSON thống nhất**<br>`core/errors.py, schemas/error.py, tests/api/test_errors.py` | 1.4 | 404, 422, 500 và lỗi DB đều trả {code, message, details}. 500 không lộ stack trace. |
| [x] 2026-12-21<br>e36b87f | 1.7 | MVP | **Khởi tạo Alembic**<br>`alembic.ini, alembic/env.py, revision đầu rỗng` | 1.3, 1.4 | `alembic upgrade head` rồi `downgrade base` chạy trên DB trống. Test tự động chạy cả hai chiều. |
| [x] 2026-12-21<br>025c3ce | 1.8 | MVP | **Khởi tạo Next.js (React, TypeScript, Tailwind)**<br>`frontend/ (sinh tự động)` | 1.1 | `npm run build` và lint đạt. Trang mặc định chạy. Không thêm thư viện ngoài trình khởi tạo. |
| [x] 2026-12-21<br>a6f1e57 | 1.9 | MVP | **Trang trạng thái hệ thống**<br>`frontend/src/app/page.tsx, lib/api.ts, components/ui/RefreshButton.tsx, lib/api.test.mjs, .env.example` | 1.5, 1.8 | Trang chủ hiển thị trạng thái backend và database gọi từ server. 503, lỗi mạng và quá thời gian đều hiển thị lỗi rõ, không sập trang. Nút kiểm tra lại hoạt động. Test Node chạy được. |
| [x] 2026-12-21<br>dựng thư mục sạch 70.3s (1.17 phút) + 27/27 BE + 8/8 FE | 1.10 | MVP | **README chạy môi trường (NFR-08)**<br>`README.md, docs/health.md, tests/unit/test_readme_setup.py, data/imports/README.md, scripts/.gitkeep` | 1.5, 1.9 | Người khác làm theo README dựng được môi trường trên thư mục sạch trong dưới 15 phút. README nêu rõ đây là công cụ không chính thức. |

<a id="phase-2"></a>

#### Phase 2 · Catalog

**Mô hình dữ liệu · mỗi nhóm bảng có một migration**

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [x] 2026-12-21<br>rev `b4eb30e93ab3` + 4/4 test 2.1 + 36/36 BE | 2.1 | MVP | **Bảng phiên bản và nguồn**<br>`models/game_version.py, models/data_source.py, models/sync_run.py, migration` | 1.7 | Có game_versions (is_sample), data_sources, sync_runs. Upgrade/downgrade đạt. |
| [x] 2026-12-21<br>rev `e165106788b4` + 4/4 test 2.2 + 40/40 BE + 5/5 E2E | 2.2 | MVP | **Bảng nhân vật theo phiên bản**<br>`models/operator.py, migration` | 2.1 | Operators (external_id duy nhất), operator_versions (duy nhất theo operator_id + game_version_id, availability). Test ràng buộc. |
| [x] 2026-12-23<br>rev `d41c1adf4844` + 5/5 test 2.3 + 45/45 BE + 5/5 E2E | 2.3 | MVP | **Bảng bản địa hóa và chỉ số**<br>`models/operator_detail.py, migration` | 2.2 | Operator_localizations (duy nhất theo operator_version_id + locale), operator_stats (level >= 1). |
| [ ] | 2.4 | MVP | **Bảng kỹ năng và hiệu ứng**<br>`models/skill.py, migration` | 2.2, D2 | Skills, skill_effects có JSONB và text[] cho provides/requires. Chỉ mục GIN. Test ghi và đọc mảng thẻ. |
| [ ] | 2.5 | MVP | **Bảng vũ khí và trang bị**<br>`models/weapon.py, models/gear.py, migration` | 2.1 | Weapons, weapon_effects, gear_sets, gear_items. Chấp nhận dữ liệu rỗng. |

**Nhập dữ liệu**

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | 2.6 | MVP | **Định dạng file nhập (JSON Schema)**<br>`data/schemas/*.json, docs/import-format.md` | 2.2–2.4, D1, D2 | Schema mô tả phiên bản, nguồn, nhân vật, kỹ năng, hiệu ứng. Có ví dụ hợp lệ và không hợp lệ. |
| [ ] | 2.7 | MVP | **Importer: đọc và kiểm tra (không ghi DB)**<br>`importers/file_importer.py, importers/validators.py` | 2.6 | Test cho thiếu trường, sai kiểu, khóa trùng, tham chiếu không tồn tại. Lỗi nêu rõ dòng và trường. |
| [ ] | 2.8 | MVP | **Importer: ghi phiên bản và nhân vật trong một giao dịch**<br>`importers/writer.py, repositories/operator_repo.py` | 2.7, 2.2, 2.3 | Gây lỗi giữa lô thì toàn bộ thay đổi bị hoàn tác, dữ liệu cũ nguyên vẹn (NFR-06). |
| [ ] | 2.9 | MVP | **Importer: ghi kỹ năng và hiệu ứng**<br>`importers/writer.py, repositories/skill_repo.py` | 2.8, 2.4 | Cùng giao dịch với 2.8. Kiểm tra tham chiếu kỹ năng tới nhân vật cùng phiên bản. |
| [ ] | 2.10 | MVP | **Nhật ký nhập lô**<br>`repositories/sync_run_repo.py, importers/runner.py` | 2.8 | Lô thành công ghi records_read/written và thời điểm. Lô lỗi ghi trạng thái thất bại bên ngoài giao dịch đã hoàn tác. |
| [ ] | 2.11 | MVP | **Lệnh CLI nhập lô (theo D5)**<br>`scripts/import_batch.py` | 2.9, 2.10, D5 | Chạy với file hợp lệ nhập thành công, với file lỗi báo lỗi và không đổi dữ liệu. |
| [ ] | 2.12 | MVP | **Dữ liệu mẫu**<br>`data/seed/*.json` | 2.6, 2.11, D1, D2 | 8–12 nhân vật tên "Sample Operator NN", phiên bản is_sample = true, đủ vai trò, đủ kiểu hiệu ứng, ít nhất một cặp xung đột và một nhân vật thiếu hiệu ứng. Nhập được bằng 2.11. |

**API catalog**

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | 2.13 | MVP | **Bộ chọn phiên bản dữ liệu**<br>`services/version_resolver.py` | 2.1, D7 | Không truyền game_version thì dùng mặc định theo D7. Phiên bản không tồn tại trả 404 đúng định dạng lỗi. |
| [ ] | 2.14 | MVP | **API danh sách nhân vật**<br>`api/v1/operators.py, schemas/operator.py, repositories/operator_repo.py` | 2.2, 2.3, 2.13 | GET /operators có limit/offset, trả data_version và is_sample_data. |
| [ ] | 2.15 | MVP | **Tìm kiếm và lọc**<br>`cùng file 2.14, migration chỉ mục` | 2.14 | Lọc theo q, rarity, element, profession, weapon_type. Kết hợp nhiều bộ lọc. Tham số sai trả 422. |
| [ ] | 2.16 | MVP | **API chi tiết nhân vật**<br>`api/v1/operators.py, schemas/operator.py` | 2.14 | GET /operators/{id} có thuộc tính và chỉ số. Id không có trả 404. |
| [ ] | 2.17 | MVP | **API kỹ năng**<br>`api/v1/operators.py, schemas/skill.py` | 2.16, 2.4 | GET /operators/{id}/skills trả kỹ năng, hiệu ứng, điều kiện. |
| [ ] | 2.18 | MVP | **API vũ khí và bộ trang bị**<br>`api/v1/weapons.py, api/v1/gear.py, schemas` | 2.5, 2.13 | GET /weapons và /gear-sets phân trang. Trả rỗng hợp lệ khi chưa có dữ liệu. |
| [ ] | 2.19 | MVP | **API lịch sử nhập**<br>`api/v1/sync.py, schemas/sync.py` | 2.10 | GET /sync/runs sắp xếp mới nhất trước, có phân trang. |

**Frontend catalog**

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | 2.20 | MVP | **Danh sách nhân vật**<br>`app/operators/page.tsx, components/operators/OperatorCard.tsx, lib/api.ts, types/operator.ts` | 2.14, 1.9 | Hiển thị danh sách từ backend, xử lý đang tải, lỗi và rỗng. |
| [ ] | 2.21 | MVP | **Tìm kiếm, bộ lọc và phân trang**<br>`components/operators/OperatorFilters.tsx, page.tsx` | 2.15, 2.20 | Bộ lọc phản ánh trong URL. Phân trang chạy đúng. |
| [ ] | 2.22 | MVP | **Trang chi tiết nhân vật và kỹ năng**<br>`app/operators/[id]/page.tsx, components/operators/SkillList.tsx` | 2.16, 2.17 | Thấy chỉ số, kỹ năng, hiệu ứng, điều kiện. Id sai hiển thị trang không tìm thấy. |
| [ ] | 2.23 | MVP | **Thanh thông tin nguồn, phiên bản và dữ liệu mẫu (FR-08)**<br>`components/layout/DataBanner.tsx, layout.tsx` | 2.14 | Mọi trang catalog hiển thị phiên bản, nguồn, thời điểm cập nhật và cảnh báo dữ liệu mẫu. |

<a id="phase-3"></a>

#### Phase 3 · Roster

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | 3.1 | MVP | **Hồ sơ người chơi và hồ sơ hiện hành**<br>`models/player_profile.py, services/current_profile.py, migration` | 1.7, D4 | Có cách xác định hồ sơ hiện hành đúng quyết định D4. Hai hồ sơ không thấy dữ liệu của nhau. |
| [ ] | 3.2 | MVP | **Bảng roster**<br>`models/player_operator.py, migration` | 3.1, 2.2 | Duy nhất theo (hồ sơ, operator_id). Xóa hồ sơ xóa roster, không xóa catalog. |
| [ ] | 3.3 | MVP | **API xem roster**<br>`api/v1/roster.py, schemas/roster.py, repositories/roster_repo.py` | 3.2 | GET /roster trả danh sách của hồ sơ hiện hành. |
| [ ] | 3.4 | MVP | **API thêm nhân vật vào roster**<br>`api/v1/roster.py, schemas` | 3.3 | POST /roster. Trùng trả 409. Nhân vật không tồn tại trả 404. Level < 1 trả 422. |
| [ ] | 3.5 | MVP | **API sửa và xóa**<br>`api/v1/roster.py` | 3.3 | PATCH và DELETE /roster/{operator_id}. Không đụng tới dòng của hồ sơ khác. |
| [ ] | 3.6 | MVP | **Roster theo phiên bản**<br>`services/roster_service.py` | 3.3, 2.13 | Với phiên bản V, nhân vật thiếu dòng ở V hoặc availability = removed bị loại khỏi tập khả dụng và có cảnh báo. Nhập phiên bản mới không làm đổi roster. |
| [ ] | 3.7 | MVP | **Frontend xem roster**<br>`app/roster/page.tsx, components/roster/RosterList.tsx` | 3.3 | Hiển thị roster, cảnh báo nhân vật không khả dụng. |
| [ ] | 3.8 | MVP | **Frontend thêm và xóa nhân vật khỏi roster**<br>`components/roster/AddOperator.tsx` | 3.4, 3.5, 3.7 | Thêm từ danh sách catalog, xóa có xác nhận, xử lý lỗi 409. |
| [ ] | 3.9 | MVP | **Frontend sửa level và trạng thái**<br>`components/roster/EditRosterItem.tsx` | 3.8 | Sửa được level và status, kiểm tra đầu vào phía giao diện và hiển thị lỗi từ backend. |

<a id="phase-4"></a>

#### Phase 4 · Thuật toán

Các thuật toán ở 4.2 và 4.4–4.14 nhận dữ liệu thuần, không gọi DB hay mạng. Riêng 4.3 là service chuẩn bị đầu vào, tách khỏi phần tính toán.

**Dữ liệu và cấu hình**

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | 4.0 | MVP | **Ba golden cases đầu tiên (viết trước khi code thuật toán)**<br>`backend/tests/fixtures/golden/*.yaml, docs/golden-cases.md` | 2.12, D2, D6 | 3 ca nhỏ có roster, mục tiêu, trọng số và đội kỳ vọng suy ra được từ quy tắc, kèm giải thích. |
| [ ] | 4.1 | MVP | **Nạp và kiểm tra cấu hình trọng số và mục tiêu**<br>`config/weights.yaml, config/goals.yaml, core/scoring_config.py` | D2, D3, D6 | Cấu hình sai (tổng min vượt k, vai trò lạ, p_max = 0, e_max = 0, ưu tiên toàn 0, trọng số âm) bị từ chối khi khởi động. |
| [ ] | 4.2 | MVP | **Kiểu dữ liệu thuần cho thuật toán**<br>`algorithms/types.py` | 4.1 | Dataclass cho nhân vật, hiệu ứng, mục tiêu, trọng số, kết quả. Không import sqlalchemy hay models. |
| [ ] | 4.3 | MVP | **Dựng đầu vào thuật toán từ dữ liệu**<br>`services/team_input.py` | 4.2, 3.6, 2.13 | Từ roster và phiên bản V tạo ra danh sách nhân vật khả dụng kèm cảnh báo. Test với dữ liệu mẫu. |

**Thành phần điểm và tìm kiếm**

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | 4.4 | MVP | **Vai trò**<br>`algorithms/roles.py` | 4.2, D2 | Xác định vai trò theo quy tắc cấu hình, nhân vật nhiều vai trò, thiếu dữ liệu thì cảnh báo. |
| [ ] | 4.5 | MVP | **Ma trận tương tác và bằng chứng**<br>`algorithms/synergy.py` | 4.2 | M[a][b] tính theo provides/requires và điều kiện tương thích, chặn ở e_max. M[a][b] khác M[b][a] khi một chiều. Loại tự tương tác. Lưu thẻ và kỹ năng làm bằng chứng. |
| [ ] | 4.6 | MVP | **Độ phù hợp mục tiêu fit(m)**<br>`algorithms/team_scoring.py (hàm fit)` | 4.2 | Đúng công thức. E(m) rỗng cho fit = 0 kèm cảnh báo. Loại hiệu ứng ngoài bảng ưu tiên nhận 0. |
| [ ] | 4.7 | MVP | **Thành phần R**<br>`algorithms/team_scoring.py (hàm r_score)` | 4.4 | Biên 0 và 1, trường hợp không có yêu cầu vai trò cho R = 1. |
| [ ] | 4.8 | MVP | **Thành phần S**<br>`algorithms/team_scoring.py (hàm s_score)` | 4.5 | K = 1 cho S = 0. Đủ biên. Chuẩn hóa theo Smax. |
| [ ] | 4.9 | MVP | **Thành phần O**<br>`algorithms/team_scoring.py (hàm o_score)` | 4.6 | Trung bình fit. Đủ biên. |
| [ ] | 4.10 | MVP | **Thành phần P**<br>`algorithms/team_scoring.py (hàm p_score)` | 4.4, 4.5 | Phạt vượt giới hạn vai trò và cặp xung đột. Không vi phạm thì P = 0. Chặn ở 1. |
| [ ] | 4.11 | MVP | **Tổng điểm và breakdown**<br>`algorithms/team_scoring.py` | 4.7–4.10 | Score đúng công thức, trả breakdown R/S/C/O/P, weights_used, cảnh báo khi w3 = 0. Làm tròn 6 chữ số. |
| [ ] | 4.12 | MVP | **Ràng buộc cứng**<br>`algorithms/constraints.py` | 4.2, D3 | Loại đội thiếu người, trùng nhân vật, thiếu nhân vật bắt buộc, chứa nhân vật bị cấm. Ràng buộc mâu thuẫn trả lỗi rõ ràng. |
| [ ] | 4.13 | MVP | **Thứ tự xếp hạng và tie-break**<br>`algorithms/ranking.py` | 4.11 | Điểm giảm dần, rồi S giảm dần, rồi từ điển operator_id. Đảo thứ tự đầu vào không đổi kết quả. |
| [ ] | 4.14 | MVP | **Vét cạn Top-K**<br>`algorithms/optimizer.py` | 4.0, 4.11–4.13 | Sinh tổ hợp có cố định thành viên bắt buộc. Min-heap giữ K đội tốt nhất. Kiểm chứng với đáp án tính tay trên golden cases. |
| [ ] | 4.15 | MVP | **Kiểm thử tính xác định (NFR-03)**<br>`tests/unit/algorithms/test_determinism.py` | 4.14 | Lặp 100 lần, gồm cả trường hợp bằng điểm, cho kết quả giống hệt. |

**API, kiểm chứng và tối ưu**

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | 4.16 | MVP | **API phân tích đội**<br>`api/v1/teams.py, schemas/team.py, services/team_service.py` | 4.3, 4.11, 4.12 | POST /teams/analyze trả score, breakdown, weights_used, data_version, warnings, is_sample_data. Đội có nhân vật không khả dụng báo ràng buộc không thỏa, không tự thay. |
| [ ] | 4.17 | MVP | **API đề xuất đội**<br>`api/v1/teams.py, services/team_service.py` | 4.14, 4.16 | POST /teams/recommend nhận goal, constraints, team_size, top_k, weights tùy chọn. Kết quả đúng định dạng. Tham số không hợp lệ trả 422. |
| [ ] | 4.18 | MVP | **Nhất quán giữa recommend và analyze**<br>`tests/api/test_team_consistency.py` | 4.16, 4.17 | Phân tích lại một đội được đề xuất cho cùng điểm và thành phần. |
| [ ] | 4.19 | MVP | **Benchmark hiệu năng (NFR-02)**<br>`scripts/benchmark_optimizer.py` | 4.14 | Đo N = 10, 20, 30, 40, k = 4, lặp nhiều lần, ghi trung bình và p95, cấu hình máy. So với ngưỡng 3 giây. |
| [ ] | 4.20 | NC | **Cắt nhánh bằng cận trên**<br>`algorithms/optimizer.py, algorithms/bounds.py` | 4.14 | Cài đặt UB(U) đúng mục 5.4, quy tắc cắt có ε. |
| [ ] | 4.21 | NC | **Kiểm thử cận trên**<br>`tests/unit/algorithms/test_bounds.py` | 4.20 | Với N ≤ 12, k = 4 và nhiều bộ trọng số, M ngẫu nhiên có hạt giống cố định, UB(U) ≥ điểm cao nhất của mọi đội mở rộng. |
| [ ] | 4.22 | NC | **Đối chiếu vét cạn và cắt nhánh**<br>`tests/unit/algorithms/test_pruning_equivalence.py` | 4.20 | Top-K giống hệt kể cả thứ tự, kể cả dữ liệu nhiều đội bằng điểm. |

**Frontend thuật toán**

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | 4.23 | MVP | **Biểu mẫu chọn mục tiêu và ràng buộc**<br>`app/teams/page.tsx, components/teams/GoalForm.tsx` | 4.17, 3.7, D6 | Chọn mục tiêu, nhân vật bắt buộc và loại trừ từ roster, K. Kiểm tra đầu vào. |
| [ ] | 4.24 | MVP | **Hiển thị Top-K**<br>`components/teams/TeamResultList.tsx, TeamCard.tsx` | 4.23 | Hiển thị đội, vai trò, điểm tổng. Trạng thái đang tải, không có đội hợp lệ và lỗi. |
| [ ] | 4.25 | MVP | **Phân tích đội tự chọn**<br>`app/teams/analyze/page.tsx` | 4.16, 4.23 | Chọn nhân vật và nhận phân tích cùng quy tắc với đề xuất. |

<a id="phase-5"></a>

#### Phase 5 · Build và combo

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | 5.1 | NC | **Chấm điểm vũ khí và trang bị theo vai trò**<br>`algorithms/build_scoring.py` | 2.5, 4.4 | Điểm có breakdown, thiếu dữ liệu thì cảnh báo, test biên. |
| [ ] | 5.2 | NC | **API đề xuất build**<br>`api/v1/builds.py, schemas/build.py, services` | 5.1 | POST /builds/recommend đúng hợp đồng, ghi rõ giới hạn đề xuất. |
| [ ] | 5.3 | NC | **Đồ thị phụ thuộc kỹ năng và thứ tự khả thi**<br>`algorithms/combo.py` | 4.5 | Sắp xếp topo, phát hiện chu trình, kiểm tra điều kiện, thời gian hồi, tài nguyên. Test trường hợp bất khả thi. |
| [ ] | 5.4 | NC | **Triển khai thành phần C(T) (nếu muốn)**<br>`algorithms/team_scoring.py` | 5.3, 4.11 | C chuẩn hóa về [0, 1]. Bật w3 > 0 không phá các test cũ. |
| [ ] | 5.5 | NC | **API phân tích combo**<br>`api/v1/combos.py, schemas/combo.py` | 5.3 | POST /combos/analyze trả thứ tự, điều kiện, xung đột. |
| [ ] | 5.6 | NC | **Giao diện build và combo**<br>`app/builds/page.tsx, components/builds/*` | 5.2, 5.5 | Hiển thị kết quả và giới hạn của mô hình. |

<a id="phase-6"></a>

#### Phase 6 · Giải thích

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | 6.1 | MVP | **Giải thích theo mẫu từ breakdown**<br>`explanation/templates.py` | 4.11 | Sinh explanation_items có component, value, evidence cho R, S, O, P. |
| [ ] | 6.2 | MVP | **Điểm yếu và cảnh báo trong giải thích**<br>`explanation/templates.py` | 6.1 | Nêu vai trò còn thiếu, hiệu ứng thiếu dữ liệu, dữ liệu mẫu. |
| [ ] | 6.3 | MVP | **Gắn giải thích vào phản hồi**<br>`schemas/team.py, services/team_service.py` | 6.2, 4.16, 4.17 | Explanation_items luôn có. Explanation_text là null khi tắt LLM. Test tắt LLM chạy toàn bộ MVP (NFR-09). |
| [ ] | 6.4 | MVP | **Hiển thị lý do và breakdown**<br>`components/teams/ScoreBreakdown.tsx, ExplanationList.tsx` | 6.3, 4.24 | Thấy điểm từng thành phần, bằng chứng, cảnh báo. |
| [ ] | 6.5 | NC | **Máy khách LLM**<br>`explanation/llm_client.py, core/config.py` | 6.3 | Timeout, giới hạn thử lại, khóa API chỉ ở biến môi trường, bật/tắt bằng cấu hình. |
| [ ] | 6.6 | NC | **Kiểm tra đầu ra LLM**<br>`explanation/validator.py` | 6.5 | Tên nhân vật, kỹ năng hoặc số liệu không có trong đầu vào thì loại văn bản. |
| [ ] | 6.7 | NC | **Dự phòng, nhãn AI và giới hạn tần suất**<br>`services/team_service.py, middleware` | 6.6 | LLM lỗi hoặc đầu ra sai thì quay về giải thích theo mẫu. Văn bản AI có nhãn. Có giới hạn tần suất. |
| [ ] | 6.8 | NC | **Test LLM giả lập**<br>`tests/unit/explanation/` | 6.7 | Giả lập bịa tên, bịa số, timeout, lỗi dịch vụ đều xử lý đúng. |

<a id="phase-7"></a>

#### Phase 7 · Đánh giá và phát hành

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | 7.1 | MVP | **Hoàn thiện giao diện (trạng thái tải, lỗi, rỗng ở mọi trang)**<br>`các trang hiện có` | 4.25, 6.4 | Kiểm tra tay từng trang với backend tắt, DB tắt, dữ liệu rỗng. |
| [ ] | 7.2 | MVP | **Kiểm thử tải API đọc (NFR-01)**<br>`scripts/load_test_read.py` | 2.15 | P95 dưới 300 ms với 500 nhân vật, ghi kết quả. |
| [ ] | 7.3 | MVP | **Báo cáo độ phủ (NFR-04)**<br>`cấu hình coverage` | 4.15 | Thuật toán ≥ 90%, toàn backend ≥ 75%, hoặc ghi rõ phần chưa đạt. |
| [ ] | 7.4 | MVP | **Mở rộng golden cases lên 15**<br>`tests/fixtures/golden/, test` | 4.0, 4.14 | Chạy ít nhất 15 ca từ bộ dữ liệu chung, lưu cấu hình gốc và báo cáo số ca đạt trên tổng số. |
| [ ] | 7.5 | MVP | **Phân tích độ nhạy trọng số**<br>`scripts/sensitivity.py` | 4.14, 7.4 | Thay từng trọng số ±20%, ghi thay đổi Top-K. |
| [ ] | 7.6 | MVP | **Phân tích đóng góp từng thành phần (ablation)**<br>`scripts/ablation.py` | 4.14, 7.4 | Tắt lần lượt S, O, P và so sánh xếp hạng. |
| [ ] | 7.7 | MVP | **Rà soát bảo mật (NFR-05)**<br>`docs/security-review.md, cấu hình CORS` | 4.17 | CORS chỉ cho origin frontend, log không chứa bí mật, không lộ stack trace, giới hạn kích thước yêu cầu, .env không nằm trong Git. |
| [ ] | 7.8 | MVP | **Kiểm tra truy vấn và chỉ mục**<br>`docs/query-review.md` | 2.15 | EXPLAIN cho truy vấn chính, chỉ mục chỉ giữ khi có số đo. |
| [ ] | 7.9 | MVP | **Báo cáo đánh giá**<br>`docs/evaluation-report.md` | 4.19, 7.2–7.6 | Có phương pháp, dữ liệu, cấu hình, kết quả, hạn chế. Không công bố số chưa đo. |
| [ ] | 7.10 | MVP | **Tài liệu kiến trúc và schema**<br>`docs/architecture.md, docs/database-schema.md` | 4.17 | Khớp với mã thực tế. |
| [ ] | 7.11 | MVP | **Cài thử trên môi trường sạch (NFR-08)**<br>`README.md` | 1.10 | Làm theo README từ thư mục trống đến chạy được. |
| [ ] | 7.12 | NC | **E2E với Playwright**<br>`frontend/e2e/*` | 4.24, 6.4 | Luồng chọn roster, đề xuất, xem giải thích chạy tự động. |
| [ ] | 7.13 | NC | **CI GitHub Actions**<br>`.github/workflows/ci.yml` | B.1 | Mỗi lần push chạy lint, test backend và frontend. |
| [ ] | 7.14 | NC | **Đánh giá bởi người chơi**<br>`docs/player-survey.md` | 7.1 | 5–10 người, thang 1–5, báo cáo trung bình, cỡ mẫu và giới hạn. |
| [ ] | 7.15 | MVP | **Báo cáo đồ án, slide và kịch bản demo (người làm)**<br>`ngoài repo hoặc docs/` | 7.9 | Diễn tập kịch bản 7–10 phút ở mục 10.3 của đặc tả. |
