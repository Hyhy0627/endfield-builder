# Nhật ký thay đổi mã nguồn

Xem [quy chuẩn ghi nhật ký](../chung/quy_tac.md#phan-2-nhat-ky) và [tiến độ từng công việc](backlog_chuc_nang.md#cong-viec). Các mục lịch sử giữ tên file, đường dẫn, trạng thái và kết quả tại thời điểm ghi. Tra [danh mục tài liệu hiện hành](../../README.md#tai-lieu) khi đường dẫn đã đổi.

<a id="tong-quan"></a>

## Tổng quan trạng thái dự án

| Hạng mục | Trạng thái | Ghi chú |
|---|---|---|
| Kiểm tra cấu trúc B.1 | Đạt (2026-12-21) | Script chạy tay đạt trên repo, 5/5 test thư mục mẫu. Tổng backend sau B.1 đạt 32/32, gồm 27 test Phase 1 bên dưới. |
| Frontend Next.js | Đã xác minh (2026-12-21) | `npm ci`, `8/8` test Node (`api.test.mjs`), `npm run lint`, `npm run build` và `5/5` Playwright E2E nghiệm thu Phase 1 (Chromium thật trên môi trường cô lập `a9e-e2e`) đều đạt |
| Backend FastAPI | Đã xác minh (2026-12-21) | 15/15 test API, 6/6 test unit và 6/6 test tích hợp DB đạt (Health 200/503 tự phục hồi trên PostgreSQL thật, hợp đồng lỗi 1.6) |
| PostgreSQL schema | Đạt 2.3 (2026-12-23) | 7 bảng catalog trên PostgreSQL 17 cô lập, head `d41c1adf4844`, alembic check sạch |
| SQLAlchemy / Alembic | Đạt (2026-12-23) | Nâng, hạ và nâng lại đạt. 5/5 ca bản dịch và chỉ số đạt |
| Team scoring engine | Chưa xác minh | Chưa triển khai (thuộc Phase 4) |
| AI explanation | Chưa xác minh | Chưa triển khai (thuộc Phase 6) |
| Official data adapter | Đã chốt D1 (2026-12-21): chưa triển khai có chủ đích | MVP dùng dữ liệu mẫu (`is_sample = true`); nguồn chính thức chỉ đối chiếu, không nhập catalog thật hay đồng bộ tài khoản và không giả định endpoint |
| Docker | Đã xác minh (2026-12-21) | PostgreSQL 17 `healthy` trên `127.0.0.1:5432`, giữ dữ liệu qua `down`/`up` với volume `pgdata` và xóa sạch bằng `down -v` |
| Automated tests | Đạt (2026-12-23) | Backend 45/45, Node 8/8, Chromium 5/5, lint, build và B.1 đạt |

## [2026-12-23] — Mục 2.3 Bản địa hóa và chỉ số nhân vật

- **Phiên bản/Commit** Chưa có, chờ duyệt.
- **Trạng thái** Hoàn thành kiểm thử trên PostgreSQL 17 cô lập.
- **Mức độ ảnh hưởng** MEDIUM
- **Phạm vi** Backend, database và kiểm thử catalog.

### 1. Mục tiêu
Lưu tên theo ngôn ngữ và chỉ số theo cấp, giữ nguyên lịch sử của từng phiên bản. Người phụ trách đã chọn chặn trùng cấp trong cùng phiên bản nhân vật.

### 2. Chi tiết thay đổi

| Loại | File | Trước | Sau |
|---|---|---|---|
| ADD | backend/app/models/operator_detail.py | Chưa có | OperatorLocalization và OperatorStat |
| MODIFY | backend/app/models/__init__.py | 5 model | Đăng ký thêm hai model cho Alembic |
| ADD | backend/alembic/versions/d41c1adf4844_add_operator_details.py | Head e165106788b4 | Tạo hai bảng và ràng buộc |
| ADD | backend/tests/integration/test_operator_details.py | Chưa kiểm tra chi tiết | 5 ca trên schema riêng |
| MODIFY | docs/tien_do/backlog_chuc_nang.md | 2.3 mở | Ghi kết quả nghiệm thu |
| MODIFY | docs/tien_do/learn.md | Đến bài 14 | Thêm bài 15 |
| MODIFY | docs/tien_do/update.md | Tổng quan 2.2 | Cập nhật tổng quan và ghi mục này |

### 3. Tác động kỹ thuật
- Cả hai bảng mới có id UUID khóa chính, operator_version_id UUID tham chiếu operator_versions.id với RESTRICT và created_at TIMESTAMPTZ. Phiên bản game và nguồn lấy qua bảng cha.
- operator_localizations có locale, name và description kiểu TEXT. Hai trường đầu bắt buộc và kiểm tra không rỗng sau btrim. UNIQUE (operator_version_id, locale), thêm index (locale, name).
- operator_stats có level INTEGER bắt buộc từ 1, UNIQUE (operator_version_id, level), hp, atk, def kiểu NUMERIC và extra JSONB tùy chọn. Mỗi UNIQUE tạo chỉ mục tương ứng.
- Nâng cấp thêm bảng trống, giữ dữ liệu cũ. Backend nạp metadata mới. Không đổi frontend, API, thuật toán, AI, nguồn nhập hoặc cấu hình. Triển khai cần chạy alembic upgrade head.

### 4. File bị ảnh hưởng
Bảy đường dẫn ở bảng mục 2. Không di chuyển hoặc xóa file.

### 5. Kiểm thử và xác minh
- Trước thay đổi 40/40 backend. Sau thay đổi pytest tests/integration/test_operator_details.py -q đạt 5/5 và pytest -q đạt 45/45, gồm nâng, hạ, nâng lại.
- alembic upgrade head và current xác nhận d41c1adf4844. alembic check không phát hiện chênh lệch. Docker Desktop ban đầu chưa chạy, đã khởi động và dùng DB tạm riêng.
- scripts/check_structure.py đạt. Node api.test.mjs đạt 8/8, npm run lint và build đạt, npm run test:e2e đạt 5/5 Chromium. Không có test bị bỏ qua. Chưa đo hiệu năng chỉ mục hoặc dựng lại clone sạch.

### 6. Rủi ro và lưu ý
Downgrade về e165106788b4 xóa hai bảng con. Sao lưu trước khi hạ nếu đã nhập dữ liệu. Chưa áp dụng lên DB dev.

### 7. Tài liệu học liên quan
[Giai đoạn 5 và 6](../chung/quy_tac.md) và [bài 15](learn.md#15-mục-23--tách-bản-dịch-và-chỉ-số-theo-phiên-bản-2026-12-23).

### 8. Việc còn lại
- [ ] Duyệt nội dung commit trước khi commit và push.

## [2026-12-21] — Mục 2.2: Bảng nhân vật theo phiên bản (operators, operator_versions)

- **Phiên bản/Commit:** Chưa có tại thời điểm ghi, tra commit chứa mục này.
- **Trạng thái:** Hoàn thành
- **Mức độ ảnh hưởng:** MEDIUM
- **Phạm vi:** Backend / Database / Test / Docs
- **Loại thay đổi:** ADD / MODIFY

### 1. Mục tiêu

Triển khai mục `2.2` của Phase 2 theo đặc tả v3 (mục 4.1–4.4): tách danh tính nhân vật bất biến (`operators`) khỏi bản ghi thuộc tính gắn với từng phiên bản game (`operator_versions`), kèm migration Alembic có thể `upgrade`/`downgrade` sạch và kiểm thử tích hợp trên PostgreSQL thật.

### 2. Chi tiết thay đổi

| Loại | Thành phần | Trước | Sau |
|---|---|---|---|
| ADD | ORM models (`backend/app/models/operator.py`) | Chưa có bảng nhân vật | Thêm `Operator` (`operators`) và `OperatorVersion` (`operator_versions`) với khóa chính UUID, FK `ON DELETE RESTRICT`, ràng buộc UNIQUE, CHECK và index truy vấn |
| MODIFY | Export model (`backend/app/models/__init__.py`) | Chỉ export 3 model mục 2.1 | Bổ sung export `Operator`, `OperatorVersion` để `Base.metadata` và Alembic tự nhận diện |
| ADD | Alembic migration `e165106788b4` | Head dừng ở `b4eb30e93ab3` (3 bảng) | Thêm `e165106788b4_add_operators_and_operator_versions.py` tạo 2 bảng mới + 3 index và `downgrade()` xóa theo thứ tự ngược |
| ADD | Integration tests (`backend/tests/integration/test_operator_models.py`) | Chưa có test cho bảng nhân vật | Thêm 4 bài test kiểm chứng schema/index, thêm nhiều phiên bản + `availability = removed`, từ chối vi phạm UNIQUE/CHECK/FK, và chặn xóa bản ghi cha (`ON DELETE RESTRICT`) |
| MODIFY | Tài liệu tiến độ & học tập | Mục 2.2 chưa hoàn thành | Cập nhật trạng thái mục `2.2` trong `backlog_chuc_nang.md`, bổ sung mục 14 trong `learn.md` và mục nhật ký này trong `update.md` |

### 3. Tác động kỹ thuật

- **Database (PostgreSQL / Alembic):**
  - Revision mới: `e165106788b4` (`down_revision = b4eb30e93ab3`), tăng từ 3 bảng lên 5 bảng.
  - Bảng `operators`:
    - Cột: `id` (`UUID` PK), `external_id` (`Text`, `NOT NULL`, `UNIQUE` toàn cục), `first_seen_version_id` (`UUID`, `NOT NULL`, FK → `game_versions.id` `ON DELETE RESTRICT`), `created_at` (`TIMESTAMPTZ`, `NOT NULL`, `DEFAULT now()`).
    - CHECK: `ck_operators_external_id_not_blank`, `ck_operators_external_id_no_whitespace` (`external_id !~ '\s'`).
    - Index: `ix_operators_first_seen_version_id (first_seen_version_id)`.
  - Bảng `operator_versions`:
    - Cột: `id` (`UUID` PK), `operator_id` (`UUID`, `NOT NULL`, FK → `operators.id` `ON DELETE RESTRICT`), `game_version_id` (`UUID`, `NOT NULL`, FK → `game_versions.id` `ON DELETE RESTRICT`), `data_source_id` (`UUID`, `NOT NULL`, FK → `data_sources.id` `ON DELETE RESTRICT`), `rarity` (`SmallInteger`, `NOT NULL`), `element` (`Text`, `NOT NULL`), `profession` (`Text`, `NOT NULL`), `weapon_type` (`Text`, `NOT NULL`), `availability` (`Text`, `NOT NULL`, `DEFAULT 'active'`), `created_at` (`TIMESTAMPTZ`, `NOT NULL`, `DEFAULT now()`).
    - UNIQUE: `uq_operator_versions_operator_game_version (operator_id, game_version_id)`.
    - CHECK: `ck_operator_versions_rarity_positive` (`rarity >= 1`), `ck_operator_versions_element_not_blank`, `ck_operator_versions_profession_not_blank`, `ck_operator_versions_weapon_type_not_blank`, `ck_operator_versions_availability_allowed` (`availability IN ('active', 'removed')`). Không khóa cứng danh sách enum hay giới hạn rarity tối đa trước khi chốt quyết định `D2`.
    - Index: `ix_operator_versions_data_source_id (data_source_id)` và composite `ix_operator_versions_version_filters (game_version_id, rarity, element, profession)`.
  - Migration `upgrade`/`downgrade` không làm mất dữ liệu bảng cũ; `downgrade` chỉ xóa 2 bảng và 3 index mới tạo trong revision này.
- **API / Frontend / AI / Thuật toán:** Không thay đổi; giữ nguyên endpoint `/api/v1/health` và giao diện hiện có.

### 4. File bị ảnh hưởng

- `backend/app/models/operator.py` (tạo mới)
- `backend/app/models/__init__.py` (chỉnh sửa)
- `backend/alembic/versions/e165106788b4_add_operators_and_operator_versions.py` (tạo mới)
- `backend/tests/integration/test_operator_models.py` (tạo mới)
- `docs/tien_do/backlog_chuc_nang.md` (chỉnh sửa)
- `docs/tien_do/learn.md` (chỉnh sửa)
- `docs/tien_do/update.md` (chỉnh sửa)

### 5. Kiểm thử và xác minh

- Kiểm tra cấu trúc: `python scripts/check_structure.py` → `Cấu trúc hợp lệ (B.1).`
- Trên PostgreSQL cô lập `a9e-v22` (cổng `55440`, đã dọn sạch bằng `docker compose -p a9e-v22 down -v`):
  - `alembic upgrade head` → `e165106788b4 (head)`
  - `alembic check` → `No new upgrade operations detected.`
  - `pytest -v tests/integration/test_operator_models.py` → **4 passed in 1.15s**
  - `pytest -v` (toàn bộ backend, gồm `test_migrations.py` chạy `upgrade` → `downgrade` → `upgrade` qua đủ 3 revision) → **40 passed in 3.31s** (0 failed, 0 skipped)
- Frontend:
  - `node --test src/lib/api.test.mjs` → **8 passed** (0 failed, 0 skipped)
  - `npm run test:e2e` (Chromium trên môi trường cô lập `a9e-e2e`, đã xác minh 0 container/volume tồn dư) → **5 passed (23.2s)** (0 failed, 0 skipped)

### 6. Ghi chú triển khai và vận hành

- Chưa có dữ liệu nhân vật mẫu (thuộc mục `2.6` trở về sau); bảng mới chỉ sẵn sàng cấu trúc và ràng buộc.
- Chưa tạo bảng đa ngôn ngữ (`operator_localized_texts`, mục `2.3`), kỹ năng/đội hình (`2.4`, `2.5`) hoặc API đọc nhân vật.

### 7. Rủi ro và giới hạn

- Các cột `element`, `profession`, `weapon_type` và giới hạn trên của `rarity` đang giữ dạng mở (`Text` không rỗng, `rarity >= 1`) do chưa chốt từ điển chính thức `D2`; khi chốt `D2` có thể bổ sung bảng tra cứu hoặc ràng buộc chặt hơn ở migration sau.

### 8. Hướng tiếp theo

- Triển khai mục `2.3` (Bảng bản địa hóa văn bản nhân vật) hoặc `2.5` theo thứ tự backlog Phase 2.

## [2026-12-21] — E2E kiểm tra Alembic head sau mục 2.1

- **Phiên bản/Commit:** Chưa có tại thời điểm ghi, tra commit chứa mục này.
- **Trạng thái:** Hoàn thành
- **Mức độ ảnh hưởng:** LOW
- **Phạm vi:** Frontend / Docs
- **Loại thay đổi:** FIX / MODIFY

### 1. Mục tiêu

Giữ phép kiểm tra revision sau khi PostgreSQL khởi động lại chính xác qua các lần bổ sung migration.

### 2. Chi tiết thay đổi

| Loại | Thành phần | Trước | Sau |
|---|---|---|---|
| FIX | E2E ca 4 | So với baseline cố định | Đọc head từ file migration trước khi nâng cấp rồi so với SQL sau khi bật lại DB |
| MODIFY | Tài liệu | Hướng dẫn đối chiếu baseline | Hướng dẫn kiểm tra head và giải thích hai nguồn dữ liệu |

### 3. Tác động kỹ thuật

Thêm một lần gọi Python trong thiết lập E2E. Giữ nguyên mã chạy frontend, backend, API, DB, migration, thuật toán, AI, nguồn dữ liệu và cấu hình triển khai. Lệnh chạy test giữ nguyên.

### 4. File bị ảnh hưởng

`frontend/e2e/phase1-health.spec.ts`, `README.md`, `docs/tien_do/learn.md`, `docs/tien_do/update.md`.

### 5. Kiểm thử và xác minh

- Trước sửa, `npm run test:e2e` đạt 3 ca, ca 4 nhận `b4eb30e93ab3` thay vì `3d165599b720`, ca 5 không chạy do chạy tuần tự.
- Sau sửa, cùng lệnh đạt 5/5 trên Chromium. `node --test src/lib/api.test.mjs` đạt 8/8. `npm run lint`, `npm run build` và `python scripts/check_structure.py` đạt.
- `python -m pytest -q` đạt 36/36 trên PostgreSQL cô lập. Không chạy chế độ mở trình duyệt của cùng bộ E2E.

### 6. Rủi ro và lưu ý

Thiết lập yêu cầu một head duy nhất, phù hợp với `upgrade head`. Chưa thử trên cây migration rỗng hoặc nhiều head.

### 7. Tài liệu học liên quan

Mục 14 của [learn.md](learn.md) và [quy tắc so sánh trước và sau](../chung/quy_tac.md#p1-2-nguyen-tac).

### 8. Việc còn lại

Đã xử lý ghi chú E2E của mục 2.1. Không cần đổi mã kỳ vọng khi thêm migration nối tiếp.

## [2026-12-21] — Mục 2.1: Bảng phiên bản và nguồn (`game_versions`, `data_sources`, `sync_runs`)

- **Phiên bản/Commit:** Chưa có tại thời điểm ghi; tra commit chứa mục nhật ký này trên nhánh `develop`.
- **Trạng thái:** Hoàn thành
- **Mức độ ảnh hưởng:** MEDIUM
- **Phạm vi:** Database / Backend / Docs
- **Loại thay đổi:** ADD / MODIFY

### 1. Mục tiêu
Khởi tạo 3 bảng nền tảng đầu tiên của Phase 2 · Catalog (`game_versions`, `data_sources`, `sync_runs`) theo đặc tả mục 4.1–4.4 và best practices PostgreSQL, kèm migration Alembic 2 chiều và bộ test tích hợp kiểm chứng đầy đủ ràng buộc & chỉ mục.

### 2. Chi tiết thay đổi

| Loại | File / Thành phần | Nội dung trước | Nội dung sau |
|---|---|---|---|
| ADD | `backend/app/models/game_version.py` (`GameVersion`) | Chưa tồn tại | Model bảng `game_versions`: `id` (`UUID` PK), `version_code` (`Text`, `UNIQUE`, not blank), `release_date` (`Date`, nullable), `status` (`Text`, default `'active'`, not blank), `is_sample` (`Boolean`, default `false`), `created_at` (`TIMESTAMPTZ`, default `now()`). |
| ADD | `backend/app/models/data_source.py` (`DataSource`) | Chưa tồn tại | Model bảng `data_sources`: `id` (`UUID` PK), `name` (`Text`, `UNIQUE`, not blank), `kind` (`Text`, not blank), `url` (`Text`, nullable), `terms_note` (`Text`, nullable), `verified_at` (`TIMESTAMPTZ`, nullable), `created_at` (`TIMESTAMPTZ`, default `now()`). |
| ADD | `backend/app/models/sync_run.py` (`SyncRun`) | Chưa tồn tại | Model bảng `sync_runs`: `id` (`UUID` PK), `data_source_id` (`UUID` FK → `data_sources.id`, `ON DELETE RESTRICT`), `game_version_id` (`UUID` FK → `game_versions.id`, nullable, `ON DELETE RESTRICT`), `started_at` (`TIMESTAMPTZ`, default `now()`), `finished_at` (`TIMESTAMPTZ`, nullable), `status` (`Text`, not blank), `records_read`/`records_written` (`Integer`, default `0`, `CHECK >= 0`), `error_summary` (`Text`, nullable), 3 index (`data_source_id`, `game_version_id`, `started_at`). |
| ADD | `backend/app/models/__init__.py` | Chưa tồn tại | Xuất chung `DataSource`, `GameVersion`, `SyncRun` để đăng ký metadata đồng bộ. |
| MODIFY | `backend/alembic/env.py` | Chưa import module model vào `Base.metadata` | Thêm `import app.models` để Alembic autogenerate nhận diện toàn bộ bảng ORM. |
| ADD | `backend/alembic/versions/b4eb30e93ab3_add_versions_sources_sync_runs.py` | Chỉ có revision gốc rỗng `3d165599b720` | Migration `b4eb30e93ab3` (revises `3d165599b720`) tạo 3 bảng `data_sources`, `game_versions`, `sync_runs` cùng ràng buộc & 3 index ở `upgrade()`, và xóa ngược thứ tự sạch sẽ ở `downgrade()`. |
| ADD | `backend/tests/integration/test_version_source_models.py` | Chưa có test riêng cho 3 bảng mục 2.1 | 4 test tích hợp trên PostgreSQL thật (schema cô lập): tạo/đọc + mặc định/timezone/ORM relationship; từ chối trùng `version_code`/`name`; kiểm tra CHECK không âm/không rỗng, FK và `ON DELETE RESTRICT`, cho phép `game_version_id=None` cho lô lỗi; kiểm tra 3 index trên `pg_indexes` và `downgrade` xóa sạch cả 3 bảng. |
| MODIFY | `docs/tien_do/backlog_chuc_nang.md`, `docs/tien_do/learn.md`, `docs/tien_do/update.md` | Mục 2.1 ở trạng thái `[ ]` | Đánh dấu `[x]` mục 2.1, bổ sung kiến thức mục 13 (so sánh cũ vs mới) và ghi mục nhật ký này. |

### 3. Tác động kỹ thuật
- Frontend: Không thay đổi mã nguồn; `node --test frontend/src/lib/api.test.mjs` đạt `8/8`.
- Backend/API: Chưa thêm route hay schema HTTP; chỉ bổ sung tầng `models/`.
- Database/migration:
  - Bảng mới: `data_sources`, `game_versions`, `sync_runs`.
  - Kiểu dữ liệu: `UUID`, `TEXT`, `TIMESTAMPTZ`, `DATE`, `BOOLEAN`, `INTEGER` (theo đặc tả 4.1 và best practices PostgreSQL).
  - Ràng buộc: PK `id` trên cả 3 bảng; UNIQUE `game_versions.version_code`, `data_sources.name`; FK `sync_runs.data_source_id` (`NOT NULL`, `RESTRICT`), `sync_runs.game_version_id` (`NULL`, `RESTRICT`); CHECK không rỗng (`version_code`, `status`, `name`, `kind`) và không âm (`records_read >= 0`, `records_written >= 0`).
  - Index mới: `ix_sync_runs_data_source_id`, `ix_sync_runs_game_version_id`, `ix_sync_runs_started_at`.
  - Revision: `b4eb30e93ab3` (từ `3d165599b720`). `upgrade` tạo đủ 3 bảng/ràng buộc/index; `downgrade` xóa sạch 3 index và 3 bảng theo thứ tự ngược (`sync_runs` → `game_versions` → `data_sources`). Không làm mất dữ liệu hiện có vì trước đó chưa có bảng ứng dụng.
- Thuật toán/AI & Nguồn dữ liệu: Không ảnh hưởng logic; `game_versions.is_sample` chuẩn bị nền phân tách dữ liệu mẫu/thật theo D1.
- Cấu hình/deployment: Không thêm dependency hay biến môi trường.
- Tương thích ngược: Tương thích ngược với toàn bộ API/DB Phase 1. Lưu ý bộ E2E Phase 1 (`frontend/e2e/phase1-health.spec.ts:274`) hiện đang so cứng `alembic_version == '3d165599b720'` (chưa sửa trong phạm vi `2.1` để tuân thủ quy tắc không sửa test cũ ngoài phạm vi).

### 4. File bị ảnh hưởng
- `backend/app/models/__init__.py`
- `backend/app/models/game_version.py`
- `backend/app/models/data_source.py`
- `backend/app/models/sync_run.py`
- `backend/alembic/env.py`
- `backend/alembic/versions/b4eb30e93ab3_add_versions_sources_sync_runs.py`
- `backend/tests/integration/test_version_source_models.py`
- `docs/tien_do/backlog_chuc_nang.md`
- `docs/tien_do/learn.md`
- `docs/tien_do/update.md`

### 5. Kiểm thử và xác minh
- `python scripts/check_structure.py` → `Cấu trúc hợp lệ (B.1).`
- Trên PostgreSQL 17 cô lập (`a9e-v21`, cổng `55437`, tự dọn `down -v`):
  - `alembic upgrade head` → `b4eb30e93ab3 (head)`.
  - `alembic check` → `No new upgrade operations detected.`
  - `pytest -v tests/integration/test_version_source_models.py` → **4 passed in 1.13s**.
  - `pytest -v` (toàn bộ backend, gồm `test_migrations.py` chạy `upgrade head → downgrade base → upgrade head` trên `b4eb30e93ab3`) → **36 passed in 2.83s** (0 failed, 0 skipped).
  - `node --test frontend/src/lib/api.test.mjs` → **8 passed** (0 failed, 0 skipped).
- Nội dung chưa kiểm chứng: Không chạy `npm run test:e2e` (do `frontend/e2e/phase1-health.spec.ts` vẫn đang so cứng revision baseline `3d165599b720` của Phase 1, cần người phụ trách duyệt cập nhật ở một lượt riêng).

### 6. Rủi ro và lưu ý
- `frontend/e2e/phase1-health.spec.ts` (mục Phase 1 E2E) đang assert cứng revision `3d165599b720`; từ khi có revision `b4eb30e93ab3`, ca số 4 của E2E sẽ lệch mã revision nếu chạy mà chưa cập nhật kỳ vọng (theo đúng lưu ý trong `README.md`).
- Giữ nguyên thay đổi riêng của người dùng ngoài phạm vi (`docs/chung/listskill.md`, `.codex/`) và không đưa vào commit.

### 7. Tài liệu học liên quan
- `docs/chung/quy_tac.md` — Giai đoạn 5 (Database & SQL) và Giai đoạn 6 (SQLAlchemy 2 và Alembic).
- `docs/tien_do/learn.md` — Mục 13: Thiết kế 3 bảng nền tảng `game_versions`, `data_sources`, `sync_runs` và migration Alembic đầu tiên (mục 2.1).

### 8. Việc còn lại
- [ ] Cân nhắc cập nhật kỳ vọng revision động trong `frontend/e2e/phase1-health.spec.ts` khi người phụ trách duyệt.
- [ ] Chức năng kế tiếp theo phụ thuộc `2.1`: mục `2.2` (Bảng nhân vật theo phiên bản: `operators`, `operator_versions`) hoặc `2.5` (Bảng vũ khí và trang bị).

## [2026-12-21] — B.1 Kiểm tra cấu trúc dự án

- **Phiên bản/Commit:** Chưa có tại thời điểm ghi, tra commit chứa mục B.1.
- **Trạng thái:** Hoàn thành
- **Mức độ ảnh hưởng:** LOW
- **Phạm vi:** DevOps / Backend / Docs
- **Loại thay đổi:** ADD / MODIFY

### 1. Mục tiêu

Phát hiện sớm bản sao sai tên, file môi trường bị Git theo dõi và phụ thuộc trái tầng trước khi triển khai Catalog.

### 2. Chi tiết thay đổi

| Loại | Thành phần | Trước | Sau |
|---|---|---|---|
| ADD | Script | Kiểm tra thủ công tên và import | Git liệt kê đường dẫn, AST kiểm tra import tĩnh, trả mã thoát và vị trí lỗi |
| ADD | Test | Test khung chạy trên repo thật | Thêm repo Git tạm cho cả trường hợp hợp lệ và vi phạm |
| MODIFY | Tài liệu | Chưa có cách chạy B.1 | Thêm hướng dẫn, kiến thức, kết quả và trạng thái |

### 3. Tác động kỹ thuật

Chỉ cần Git và thư viện chuẩn Python. Giữ nguyên frontend, backend ứng dụng, API, database, migration, thuật toán, AI, nguồn dữ liệu và cấu hình triển khai.

### 4. File bị ảnh hưởng

- `scripts/check_structure.py`, `backend/tests/unit/test_check_structure.py`
- `README.md`, `docs/tien_do/backlog_chuc_nang.md`, `docs/tien_do/learn.md`, `docs/tien_do/update.md`

### 5. Kiểm thử và xác minh

- Lần đầu chạy trực tiếp trên Windows lỗi mã hóa tiếng Việt khi chuyển hướng đầu ra. Đã đặt UTF-8 trong script, bỏ ép UTF-8 ở tiến trình test và thử tên file có dấu. `python scripts/check_structure.py` đạt.
- Trong `backend/`, `python -m pytest tests/unit/test_check_structure.py -q` đạt 5/5. `python -m pytest -q` đạt 32/32 với PostgreSQL Compose cô lập, đã dọn volume tạm.
- Trong `frontend/`, `node --test src/lib/api.test.mjs` đạt 8/8, `npm run lint` và `npm run build` đạt, `npm run test:e2e` đạt 5/5. Không chạy lại chế độ mở trình duyệt của cùng bộ E2E.

### 6. Rủi ro và lưu ý

Script đọc bản làm việc để kiểm tra import tĩnh. Cần xem diff đã stage khi chỉ đưa một phần file vào commit. Không phát hiện import động.

### 7. Tài liệu học liên quan

Mục 13 của [learn.md](learn.md) và [quy tắc so sánh trước và sau](../chung/quy_tac.md#p1-2-nguyen-tac).

### 8. Việc còn lại

Import-linter và pre-commit thuộc B.2 và B.3, chưa triển khai.

## [2026-12-21] — Tách 2 chế độ chạy E2E Playwright (`test:e2e` ngầm và `test:e2e:headed` mở trình duyệt)

- **Phiên bản/Commit:** Chưa có tại thời điểm ghi; tra commit chứa mục nhật ký này trên nhánh `develop`.
- **Trạng thái:** Hoàn thành
- **Mức độ ảnh hưởng:** LOW
- **Phạm vi:** Frontend / DevOps / Docs
- **Loại thay đổi:** MODIFY / CONFIG

### 1. Mục tiêu
Cho phép người phát triển chọn tách biệt 1 trong 2 chế độ khi chạy E2E Phase 1: chạy ngầm nhanh (`npm run test:e2e`) hoặc mở cửa sổ Chromium trực tiếp có làm chậm thao tác (`npm run test:e2e:headed`, `slowMo: 500ms`) để quan sát rõ từng bước bấm nút và chuyển trạng thái UI.

### 2. Chi tiết thay đổi

| Loại | File / Thành phần | Nội dung trước | Nội dung sau |
|---|---|---|---|
| CONFIG / MODIFY | `frontend/playwright.config.ts` | Chỉ có 1 project `chromium` với `headless: true`, không có `slowMo`. | Tách thành 2 project rõ ràng: `chromium` (`headless: true`, không làm chậm) và `chromium-headed` (`headless: false`, `launchOptions: { slowMo: 500 }`) để hoạt động nhất quán trên mọi worker process và hệ điều hành. |
| CONFIG / MODIFY | `frontend/package.json` | Chỉ có 1 script `"test:e2e": "playwright test"`. | Cập nhật `"test:e2e": "playwright test --project=chromium"` và bổ sung `"test:e2e:headed": "playwright test --project=chromium-headed"`. |
| MODIFY | `docs/learn.md` | Mục 12 mới mô tả cấu hình 1 project `chromium`. | Bổ sung so sánh cũ vs mới về tách project `chromium` / `chromium-headed` và lý do không đọc `process.argv` trực tiếp trong worker Playwright. |
| MODIFY | `docs/update.md` | Chưa có mục ghi nhận lần tách 2 chế độ E2E. | Cập nhật bảng tổng quan và thêm mục nhật ký này. |

### 3. Tác động kỹ thuật
- Frontend: Chỉ thay đổi cấu hình Playwright và script npm; không sửa mã ứng dụng hay thêm dependency mới.
- Backend/API, Database/migration, Thuật toán/AI, Nguồn dữ liệu: Không ảnh hưởng.
- Cấu hình/deployment: Không thêm biến môi trường; lưu ý chạy trực tiếp `npx playwright test` mà không truyền `--project` sẽ chạy cả 2 project — dùng `npm run test:e2e` hoặc `npm run test:e2e:headed` để chọn đúng 1 chế độ.
- Tương thích ngược: `npm run test:e2e` giữ nguyên hành vi chạy ngầm 5 ca; bổ sung `npm run test:e2e:headed` để xem trực tiếp.

### 4. File bị ảnh hưởng
- `frontend/playwright.config.ts`
- `frontend/package.json`
- `docs/learn.md`
- `docs/update.md`

### 5. Kiểm thử và xác minh
- `npm run lint` (trong `frontend/`): **đạt** (0 lỗi).
- `npm run build` (trong `frontend/`): **đạt** (Next.js 16.5.3 Turbopack + TypeScript).
- `node --test src/lib/api.test.mjs` (trong `frontend/`): **8 passed** (0 failed, 0 skipped).
- `npm run test:e2e` (`--project=chromium`): **5 passed (22.0s)** (0 failed, 0 skipped).
- `npm run test:e2e:headed` (`--project=chromium-headed`, `slowMo: 500ms`): **5 passed (23.8s)** (0 failed, 0 skipped; thời gian thao tác UI tăng đúng theo `slowMo`, ví dụ ca 2 từ `1.0s` → `2.0s`, ca 5 từ `242ms` → `659ms`).
- Kiểm tra dọn dẹp `a9e-e2e`: `0` container, `0` volume, `0` network còn sót lại.
- Nội dung chưa kiểm chứng: Không chạy lại backend `pytest` vì không thay đổi mã backend.

### 6. Rủi ro và lưu ý
- Giữ nguyên thay đổi `.md` cục bộ ngoài phạm vi trong `AGENTS.md` và `README.md`, không đưa vào commit chức năng này.

### 7. Tài liệu học liên quan
- `docs/quy_tac.md` — Giai đoạn 10: Kiểm thử End-to-End.
- `docs/learn.md` — Mục 12 (cập nhật tách project `chromium` vs `chromium-headed`).

### 8. Việc còn lại
- [ ] Cập nhật thêm dòng lệnh `npm run test:e2e:headed` vào `README.md` khi người phụ trách muốn gom cùng thay đổi tài liệu `README.md`.

## [2026-12-21] — Bộ kiểm thử E2E nghiệm thu Phase 1 bằng Playwright trên môi trường cô lập

- **Phiên bản/Commit:** Chưa có tại thời điểm ghi; tra commit chứa mục nhật ký này trên nhánh `develop`.
- **Trạng thái:** Hoàn thành
- **Mức độ ảnh hưởng:** MEDIUM
- **Phạm vi:** Frontend / Backend / Database / DevOps / Docs
- **Loại thay đổi:** ADD / MODIFY / CONFIG

### 1. Mục tiêu
Bổ sung bộ kiểm thử End-to-End (E2E) nghiệm thu trọn luồng Phase 1 (`Next.js → FastAPI → PostgreSQL`) trên trình duyệt Chromium thật bằng Playwright, chạy trên môi trường test cô lập hoàn toàn khỏi stack phát triển cục bộ (`a9e-e2e`, cổng riêng `55432`/`18000`/`13000`, mật khẩu ngẫu nhiên trong bộ nhớ, tự dọn sạch volume khi kết thúc).

### 2. Chi tiết thay đổi

| Loại | File / Thành phần | Nội dung trước | Nội dung sau |
|---|---|---|---|
| CONFIG / MODIFY | `frontend/package.json`, `frontend/package-lock.json` | Chưa cài `@playwright/test` và chưa có script `test:e2e`. | Cài `@playwright/test` (`1.66.1`, devDependency, 0 vulnerabilities) theo phê duyệt của người phụ trách và thêm script `"test:e2e": "playwright test"`. |
| ADD | `frontend/playwright.config.ts` | Chưa có cấu hình Playwright. | Cấu hình Playwright chạy tuần tự (`workers: 1`, `fullyParallel: false`, `retries: 0`, `timeout: 120s`) trên dự án `chromium` với `testDir: "./e2e"` và lưu trace khi lỗi. |
| ADD | `frontend/e2e/phase1-health.spec.ts` | Chưa có bộ E2E nghiệm thu trình duyệt thật cho Phase 1. | Thêm 5 kịch bản E2E tuần tự trên môi trường cô lập (`a9e-e2e`, `POSTGRES_PORT=55432`, `BACKEND_PORT=18000`, `FRONTEND_PORT=13000`, `POSTGRES_PASSWORD` ngẫu nhiên): (1) hợp đồng `/api/v1/health` 200 + `/docs` + 404 JSON chuẩn `1.6`; (2) trang chủ khỏe mạnh và bấm `Kiểm tra lại` chứng minh `router.refresh()` không reload cứng; (3) tắt PostgreSQL không restart backend → 503 an toàn và bấm `Kiểm tra lại` cập nhật UI; (4) bật lại PostgreSQL giữ revision `3d165599b720` trong volume và tự phục hồi 200 + UI; (5) tắt FastAPI → bấm `Kiểm tra lại` không sập trang và báo PostgreSQL `Chưa xác định`. Tự dọn tiến trình và `docker compose -p a9e-e2e down -v` trong `afterAll`. |
| CONFIG / MODIFY | `frontend/.gitignore`, `frontend/eslint.config.mjs` | Chưa loại trừ thư mục báo cáo/kết quả Playwright. | Thêm `/playwright-report/`, `/test-results/`, `/blob-report/` vào `frontend/.gitignore` và `playwright-report/**`, `test-results/**` vào `globalIgnores` của ESLint. |
| MODIFY | `docs/endfield_ai_team_builder_v3.md` | Tổng quan Phase 1 chưa ghi nhận bộ E2E Playwright. | Bổ sung ghi nhận `5/5` Playwright E2E đạt trong phần tóm tắt Phase 1. |
| MODIFY | `docs/learn.md` | Có 11 mục kiến thức. | Bổ sung mục 12 giải thích bản chất E2E Playwright, cô lập môi trường test, kiểm chứng soft refresh `router.refresh()` và so sánh cũ vs mới. |
| MODIFY | `docs/update.md` | Bảng tổng quan chưa có E2E và mục mới nhất là `1.10`. | Cập nhật bảng tổng quan trạng thái dự án và thêm mục nhật ký này (không chỉnh sửa `docs/quy_tac.md`). |

### 3. Tác động kỹ thuật
- Frontend: Thêm devDependency `@playwright/test` và script `npm run test:e2e`; không sửa mã ứng dụng trong `frontend/src/`; `npm run lint`, `npm run build` và `8/8` test Node đạt.
- Backend/API: Không sửa mã backend; bộ E2E gọi trực tiếp `uvicorn app.main:app` và `alembic upgrade head` từ `backend/.venv` trên cổng riêng `18000`.
- Database/migration: Không sửa schema hay revision; dùng stack Compose riêng `a9e-e2e` (volume riêng `a9e-e2e_pgdata`, DB `endfield_e2e`) và xóa sạch bằng `docker compose -p a9e-e2e down -v` sau khi chạy.
- Thuật toán/AI & Nguồn dữ liệu: Không ảnh hưởng.
- Cấu hình/deployment: Bổ sung `frontend/playwright.config.ts`, cập nhật `frontend/.gitignore` và `frontend/eslint.config.mjs`; không tạo `.env`, không ghi mật khẩu vào file hay log.
- Tương thích ngược: Hoàn toàn tương thích ngược; không ảnh hưởng môi trường dev mặc định (`a9e`, cổng `5432`/`8000`/`3000`).

### 4. File bị ảnh hưởng
- `frontend/package.json`
- `frontend/package-lock.json`
- `frontend/playwright.config.ts`
- `frontend/e2e/phase1-health.spec.ts`
- `frontend/.gitignore`
- `frontend/eslint.config.mjs`
- `docs/endfield_ai_team_builder_v3.md`
- `docs/learn.md`
- `docs/update.md`

### 5. Kiểm thử và xác minh
- `npm run lint` (trong `frontend/`): **đạt** (0 lỗi, 0 cảnh báo).
- `npm run build` (trong `frontend/`): **đạt** (Next.js 16.5.3 Turbopack + TypeScript strict).
- `node --test src/lib/api.test.mjs` (trong `frontend/`): **8 passed** (0 failed, 0 skipped; còn cảnh báo `MODULE_TYPELESS_PACKAGE_JSON` sẵn có).
- `npm run test:e2e` (trong `frontend/`): **5 passed (31.4s)** trên Chromium thật (`phase1-health.spec.ts` 5/5 đạt).
- Kiểm tra dọn dẹp môi trường cô lập: `docker volume ls --filter name=a9e-e2e` và `docker ps -a --filter name=a9e-e2e` đều trống hoàn toàn.
- Hồi quy backend (`pytest -v tests/unit tests/api`): **21 passed in 1.29s** (0 failed, 0 skipped).
- Nội dung chưa kiểm chứng trong lượt chạy lệnh riêng cuối: 6 test tích hợp DB Python trong `tests/integration/` (vừa chạy đạt 6/6 ở lượt kiểm tra Phase 1 ngay trước đó, không có thay đổi nào ở `backend/` hay `docker-compose.yml`).

### 6. Rủi ro và lưu ý
- Chạy `npm run test:e2e` yêu cầu Docker Desktop đang bật, đã có `backend/.venv` và đã cài trình duyệt Chromium (`npx playwright install chromium` khi dựng trên máy mới).
- Các cổng test riêng mặc định là `55432` (PostgreSQL), `18000` (FastAPI) và `13000` (Next.js); có thể ghi đè qua `E2E_POSTGRES_PORT`, `E2E_BACKEND_PORT`, `E2E_FRONTEND_PORT` nếu trùng cổng cục bộ.

### 7. Tài liệu học liên quan
- `docs/quy_tac.md` — Giai đoạn 2 (Next.js App Router, `router.refresh()`) và Giai đoạn 10 (Docker & End-to-end testing).
- `docs/learn.md` — Mục 12: Kiểm thử E2E nghiệm thu Phase 1 bằng Playwright trên môi trường cô lập.

### 8. Việc còn lại
- [ ] Phase 1 đã nghiệm thu trọn vẹn cả test tự động lẫn E2E trình duyệt thật; sẵn sàng chuyển sang `B.1` (`scripts/check_structure.py`) hoặc `2.1` (Phase 2 · Catalog) khi người phụ trách chọn.

## [2026-12-21] — Mục 1.10: README chạy môi trường trên thư mục sạch (NFR-08)

- **Phiên bản/Commit:** Chưa có tại thời điểm ghi; tra commit chứa mục nhật ký này trên nhánh `develop`.
- **Trạng thái:** Hoàn thành
- **Mức độ ảnh hưởng:** LOW
- **Phạm vi:** Docs / DevOps / Backend
- **Loại thay đổi:** ADD / MODIFY / FIX

### 1. Mục tiêu
Hoàn tất mục `1.10` (NFR-08): bổ sung tuyên bố công cụ không chính thức và hướng dẫn dựng đủ cả 3 lớp (PostgreSQL → Backend FastAPI → Frontend Next.js) trong `README.md`, đồng bộ `docs/health.md`, thêm unit test khóa nội dung/liên kết README và chạy kiểm chứng dựng thực tế trên một thư mục clone sạch hoàn toàn trong dưới 15 phút.

### 2. Chi tiết thay đổi

| Loại | File / Thành phần | Nội dung trước | Nội dung sau |
|---|---|---|---|
| MODIFY | `README.md` | Thiếu tuyên bố công cụ không chính thức, thiếu hướng dẫn chạy Frontend Next.js (`npm ci`, `BACKEND_URL`, `npm run dev`), có link gãy tới `quy_tac_cau_truc_thu_muc.md`. | Bổ sung tuyên bố công cụ cộng đồng không chính thức (không liên kết Gryphline/Hypergryph/SKPORT, không yêu cầu tài khoản/cookie/token game); tổ chức lại thành quy trình 4 bước từ thư mục sạch gồm PostgreSQL, Backend FastAPI, Frontend Next.js và bước xác minh; sửa toàn bộ liên kết tài liệu sang các file đang tồn tại. |
| MODIFY | `docs/health.md` | Dòng kiểm chứng cuối vẫn ghi 3 test DB thất bại do Docker chưa chạy. | Bổ sung ghi nhận kiểm chứng thành công các test tích hợp DB và phục hồi Health 503 → 200 trên PostgreSQL 17 thật. |
| ADD | `backend/tests/unit/test_readme_setup.py` | Chưa có test kiểm tra nội dung và liên kết README. | Thêm 3 unit test: kiểm tra tuyên bố không chính thức & không đòi bí mật game, kiểm tra đủ lệnh dựng full-stack, và quét xác nhận 100% liên kết file tương đối trong `README.md` tồn tại thật. |
| ADD / FIX | `data/imports/README.md`, `scripts/.gitkeep` | `data/` và `scripts/` rỗng nên biến mất sau `git clone`, khiến `test_repo_setup.py` báo lỗi khi dựng từ thư mục sạch. | Thêm file giữ thư mục (`data/imports/README.md` vốn đã có ngoại lệ trong `.gitignore` và `scripts/.gitkeep`) để mọi bản clone sạch giữ nguyên khung thư mục gốc mà không sửa test cũ. |
| MODIFY | `docs/endfield_ai_team_builder_v3.md` | Mục 1.10 ở trạng thái `[ ]`, Phase 1 có 8 mục đạt. | Đánh dấu `[x]` mục 1.10 kèm bằng chứng dựng thư mục sạch `70.3s` (`1.17` phút), cập nhật Phase 1 lên `9/10` mục đạt. |
| MODIFY | `docs/learn.md` | Có 10 mục kiến thức (tới mục 1.1). | Bổ sung mục 11 giải thích bài học từ kiểm chứng clone sạch (Git không theo dõi thư mục rỗng, `npm ci` vs `npm install`, đo NFR-08 thực nghiệm) và so sánh cũ vs mới. |
| MODIFY | `docs/quy_tac.md` | Bảng tổng quan mục 10 ghi Frontend `Một phần`, Automated tests `24/24`. | Cập nhật `Frontend Next.js` (`Đã xác minh 2026-12-21`: `npm ci`, `8/8` Node test, `lint`, `build` và HTTP 200 sống) và `Automated tests` (`27/27` backend + `8/8` Node). |
| MODIFY | `docs/update.md` | Mục mới nhất là 1.1. | Thêm mục nhật ký `[2026-12-21]` cho mục 1.10. |

### 3. Tác động kỹ thuật
- Frontend: Không thay đổi mã nguồn; đã kiểm chứng `npm ci`, `node --test src/lib/api.test.mjs` (`8/8`), `npm run lint`, `npm run build` và render sống HTTP 200 trên `http://127.0.0.1:3000`.
- Backend/API: Không thay đổi mã ứng dụng; thêm 3 unit test trong `backend/tests/unit/test_readme_setup.py`.
- Database/migration: Không thay đổi schema hay revision; `alembic upgrade head` đạt trên bản clone sạch.
- Thuật toán/AI & Nguồn dữ liệu: Không ảnh hưởng logic; nhắc rõ tuyên bố công cụ không chính thức và không yêu cầu thông tin đăng nhập game ngay đầu `README.md`.
- Cấu hình/deployment: Không đổi `.gitignore` hay `docker-compose.yml`; thêm 2 file giữ thư mục `data/imports/README.md` và `scripts/.gitkeep` để clone sạch khớp cấu trúc mục 3.2.
- Tương thích ngược: Hoàn toàn tương thích ngược.

### 4. File bị ảnh hưởng
- `README.md`
- `docs/health.md`
- `backend/tests/unit/test_readme_setup.py`
- `data/imports/README.md`
- `scripts/.gitkeep`
- `docs/endfield_ai_team_builder_v3.md`
- `docs/learn.md`
- `docs/quy_tac.md`
- `docs/update.md`

### 5. Kiểm thử và xác minh
- **Kiểm chứng dựng từ thư mục clone sạch** (`%TEMP%\a9e-clean-1-10`, không có sẵn `.venv`, `node_modules`, `.next` hay volume Docker):
  - Lần chạy 1: phát hiện lỗi thật `test_repo_setup.py` thất bại vì `data/` và `scripts/` không tồn tại sau `git clone` → sửa bằng `data/imports/README.md` + `scripts/.gitkeep` (không sửa test cũ).
  - Lần chạy 2:
    - Bước 1 PostgreSQL (`docker compose up -d --wait` + `SELECT 1`): **OK** (`6.6s`).
    - Bước 2 Backend (`venv` + `pip install -r requirements.txt` + `pip check` + `alembic upgrade head` + `pytest -q`): **27 passed in 1.22s** (`30.0s` cộng dồn).
    - Bước 3 Frontend (`npm ci` + `node --test src/lib/api.test.mjs` 8/8 + `npm run lint` + `npm run build`): **OK** (`67.2s` cộng dồn).
    - Bước 4 Kiểm tra HTTP sống: `GET http://127.0.0.1:8000/api/v1/health` → **200** `{"backend":"ok","database":"ok"}`; `GET http://127.0.0.1:3000` → **200** hiển thị `Trạng thái hệ thống`, `Hệ thống hoạt động bình thường`, `FastAPI`, `PostgreSQL`.
    - **Tổng thời gian dựng sạch:** **`70.3` giây (`1.17` phút < `15` phút — đạt NFR-08)**.
    - Dọn sạch tiến trình, `docker compose down -v` và xóa `%TEMP%\a9e-clean-1-10`.
- **Kiểm tra verbose trên repo chính:**
  - `pytest -v tests/unit/test_readme_setup.py` → **3 passed in 0.04s**.
  - `pytest -v tests/unit tests/api` → **21 passed in 1.12s**.
- Nội dung chưa kiểm chứng: Kiểm chứng trên máy Windows thứ hai chưa cài sẵn image Docker/cache pip-npm (trên máy hiện tại image `postgres:17-alpine` và cache mạng đã có sẵn một phần, vẫn còn biên dư lớn so với ngưỡng 15 phút).

### 6. Rủi ro và lưu ý
- Thời gian `70.3s` đo trên máy đã có sẵn Docker Desktop, Python 3.13, Node 24 và image `postgres:17-alpine`; trên máy hoàn toàn chưa tải image/gói, thời gian tải mạng sẽ tăng thêm nhưng các lệnh dựng trong `README.md` đã được xác minh chạy liền mạch từ đầu tới cuối.

### 7. Tài liệu học liên quan
- `docs/quy_tac.md` — Giai đoạn 0 (Git & môi trường) và Giai đoạn 10 (Docker, kiểm thử và triển khai).
- `docs/learn.md` — Mục 11: Dựng môi trường từ thư mục clone sạch, thư mục rỗng trong Git và kiểm thử tài liệu `README.md` (mục 1.10).

### 8. Việc còn lại
- [ ] Phase 1 chỉ còn duy nhất mục `1.2` (người phụ trách tự duyệt quyết định `D1` dựa trên `docs/data-source.md`).

## [2026-12-21] — Mục 1.1: Khởi tạo Git và khung repo

- **Phiên bản/Commit:** Chưa có tại thời điểm ghi; tra commit chứa mục nhật ký này trên nhánh `develop`.
- **Trạng thái:** Hoàn thành
- **Mức độ ảnh hưởng:** LOW
- **Phạm vi:** DevOps / Docs
- **Loại thay đổi:** ADD / MODIFY / DELETE / CONFIG

### 1. Mục tiêu
Hoàn tất tiêu chí nghiệm thu mục `1.1`: đưa cây làm việc Git về trạng thái sạch hoàn toàn theo lựa chọn của người phụ trách (giữ `docs/` và thêm `.agents/` vào `.gitignore`, đồng bộ `AGENTS.md`, bỏ 2 file tài liệu cũ ở thư mục gốc), xác minh `git check-ignore --no-index .env` không tạo file bí mật và bổ sung file unit test riêng cho khung repo.

### 2. Chi tiết thay đổi

| Loại | File / Thành phần | Nội dung trước | Nội dung sau |
|---|---|---|---|
| CONFIG / MODIFY | `.gitignore` | Chưa có quy tắc bỏ qua `docs/` (cho file mới chưa theo dõi) và `.agents/`. | Giữ `docs/` và bổ sung `.agents/` để các tài liệu cục bộ mới trong `docs/` và 8 skill FE cài cục bộ trong `.agents/` không làm bẩn `git status`; vẫn giữ nguyên quy tắc bỏ qua `.env` và `.env.*` (`!.env.example`). |
| ADD | `backend/tests/unit/test_repo_setup.py` | Chưa có unit test tự động cho khung repo và quy tắc bỏ qua bí mật. | Thêm 3 ca test: kiểm tra đủ file/thư mục khung ở gốc (`AGENTS.md`, `.gitignore`, `.env.example`, `README.md`, `docker-compose.yml`, `frontend/`, `backend/`, `data/`, `docs/`, `scripts/`), kiểm tra `git check-ignore -v --no-index .env` / `.env.local` / `.agents/...` mà không tạo `.env` thật, và kiểm tra `git ls-files` không theo dõi `.env`, `*.pem`, `*.key`, `*.p12`, `*.pfx`. |
| MODIFY | `AGENTS.md` | Bản rút gọn 63 dòng, trỏ tới `docs/update.md` cũ và tên skill cũ. | Cập nhật đầy đủ quy tắc học tập (so sánh cũ vs mới vào `docs/learn.md`), quy chuẩn nhật ký vào `docs/update.md` (chỉ ghi khi code thay đổi), liên kết tới `docs/quy_tac.md` và tên skill `lam-mot-chuc-nang`. |
| DELETE | `mau-yeu-cau-va-bao-cao.md`, `quy_tac_cau_truc_thu_muc.md` (thư mục gốc) | Nằm ở thư mục gốc repo. | Đã xóa bản ở thư mục gốc theo xác nhận của người phụ trách (bản cục bộ nằm trong `docs/` được giữ ngoài Git bởi quy tắc `docs/` trong `.gitignore`). Không ảnh hưởng mã ứng dụng, DB hay API. |
| MODIFY | `docs/endfield_ai_team_builder_v3.md` | Mục 1.1 ở trạng thái `[ ]`, Phase 1 có 7 mục đạt. | Đánh dấu `[x]` mục 1.1 kèm ngày `2026-12-21` và bằng chứng; cập nhật tổng quan Phase 1 lên 8 mục đạt. |
| MODIFY | `docs/learn.md` | Có 9 mục kiến thức (tới mục 1.3). | Bổ sung mục 10 giải thích cơ chế `tracked` vs `untracked` với `.gitignore`, lệnh `git check-ignore --no-index` và so sánh cũ vs mới cho mục 1.1. |
| MODIFY | `docs/quy_tac.md` | Bảng tổng quan mục 10 ghi `21/21` test backend. | Cập nhật trạng thái `Automated tests` lên `24/24` backend (`3` unit + `15` API + `6` tích hợp DB) và `8/8` frontend Node. |
| MODIFY | `docs/update.md` | Mục mới nhất là 1.3. | Thêm mục nhật ký `[2026-12-21]` cho mục 1.1. |

### 3. Tác động kỹ thuật
- Frontend: Không ảnh hưởng mã nguồn; `node --test frontend/src/lib/api.test.mjs` đạt `8/8`.
- Backend/API: Không ảnh hưởng mã ứng dụng; bổ sung 3 unit test trong `backend/tests/unit/test_repo_setup.py`.
- Database/migration: Không ảnh hưởng schema hay migration.
- Thuật toán/AI: Đồng bộ chỉ dẫn làm việc cho AI trong `AGENTS.md` (skill `lam-mot-chuc-nang`, quy tắc học/so sánh cũ vs mới, nhật ký chỉ ghi khi code đổi).
- Nguồn dữ liệu: Không ảnh hưởng.
- Cấu hình/deployment: Cập nhật `.gitignore` (thêm `docs/` cho file chưa theo dõi và `.agents/`); không tạo `.env`, không commit bí mật.
- Tương thích ngược: 6 file vốn đã theo dõi trong `docs/` (`data-source.md`, `endfield_ai_team_builder_v3.md`, `health.md`, `learn.md`, `quy_tac.md`, `update.md`) vẫn tiếp tục được Git theo dõi bình thường; các file mới trong `docs/` và `.agents/` chỉ nằm cục bộ.

### 4. File bị ảnh hưởng
- `.gitignore`
- `AGENTS.md`
- `backend/tests/unit/test_repo_setup.py`
- `mau-yeu-cau-va-bao-cao.md` (DELETE)
- `quy_tac_cau_truc_thu_muc.md` (DELETE)
- `docs/endfield_ai_team_builder_v3.md`
- `docs/learn.md`
- `docs/quy_tac.md`
- `docs/update.md`

### 5. Kiểm thử và xác minh
- `git check-ignore -v --no-index .env` → `.gitignore:2:.env	.env` (không tạo file `.env`).
- `pytest -v tests/unit/test_repo_setup.py` → **3 passed in 0.18s**.
- Toàn bộ backend `pytest -v` (chạy với PostgreSQL tạm rồi dọn bằng `docker compose down -v`) → **24 passed in 1.15s** (3 unit + 15 API + 6 tích hợp DB, 0 failed, 0 skipped).
- `node --test frontend/src/lib/api.test.mjs` → **8 passed** (0 failed, 0 skipped; còn cảnh báo `MODULE_TYPELESS_PACKAGE_JSON` có sẵn).
- Sau commit: kiểm tra `git status --short` trả về rỗng (Git sạch hoàn toàn).
- Nội dung chưa kiểm chứng: Không chạy `npm run lint`/`npm run build` frontend vì không sửa mã frontend.

### 6. Rủi ro và lưu ý
- Vì `.gitignore` có `docs/`, khi cần đưa một file tài liệu mới trong `docs/` lên Git sau này phải dùng `git add -f <file>` (hoặc bỏ dòng `docs/` khỏi `.gitignore`).
- Hai file `mau-yeu-cau-va-bao-cao.md` và `quy_tac_cau_truc_thu_muc.md` không còn trên nhánh remote sau khi xóa ở gốc (bản hiện hành giữ cục bộ trong `docs/`).

### 7. Tài liệu học liên quan
- `docs/quy_tac.md` — Giai đoạn 0: Nền tảng phát triển phần mềm (Git, `.gitignore`, bảo vệ bí mật).
- `docs/learn.md` — Mục 10: Quản lý `.gitignore`, trạng thái `tracked` vs `untracked` trong Git và kiểm thử khung repo (mục 1.1).

### 8. Việc còn lại
- [ ] Còn 2 mục mở ở Phase 1: `1.2` (người phụ trách duyệt D1) và `1.10` (`README.md` chạy đầy đủ môi trường + tuyên bố công cụ không chính thức).

## [2026-12-21] — Mục 1.3: PostgreSQL qua Docker Compose

- **Phiên bản/Commit:** Chưa có tại thời điểm ghi; tra commit chứa mục nhật ký này trên nhánh `develop`.
- **Trạng thái:** Hoàn thành
- **Mức độ ảnh hưởng:** MEDIUM
- **Phạm vi:** Database / DevOps / Backend / Docs
- **Loại thay đổi:** ADD / MODIFY

### 1. Mục tiêu
Hoàn tất toàn bộ tiêu chí nghiệm thu mục `1.3` (PostgreSQL qua Docker Compose): bổ sung hướng dẫn rõ lệnh xóa volume thử nghiệm (`docker compose down -v`), bổ sung file test tích hợp riêng cho hợp đồng cấu hình + kết nối qua biến môi trường + độ bền dữ liệu, kiểm chứng thực tế giữ dữ liệu qua chu kỳ `down`/`up` với volume `pgdata` thật, và chạy lại toàn bộ 3 test tích hợp DB cũ cùng bộ test backend/frontend.

### 2. Chi tiết thay đổi

| Loại | File / Thành phần | Nội dung trước | Nội dung sau |
|---|---|---|---|
| ADD | `backend/tests/integration/test_postgres_compose.py` | Chưa có file test riêng cho mục 1.3 | Thêm 3 ca test: kiểm tra hợp đồng `docker-compose.yml` + `.env.example` (image PostgreSQL 17, bind `127.0.0.1`, volume `pgdata`, healthcheck `pg_isready`, `POSTGRES_PASSWORD` không hardcode), kiểm tra kết nối qua biến môi trường (`current_database`, `current_user`, version >= 17), và kiểm tra dữ liệu đã commit bền vững giữa các kết nối trên schema riêng tự dọn sạch. |
| MODIFY | `README.md` (mục `Dừng và chạy lại`) | Chỉ nhắc tránh dùng `down -v`, chưa có khối lệnh rõ hướng dẫn xóa volume thử nghiệm khi cần | Bổ sung mục con `Xóa volume thử nghiệm khi cần dựng lại DB trống` kèm lệnh `docker compose down -v` và `docker volume ls --filter name=a9e`. |
| MODIFY | `docs/endfield_ai_team_builder_v3.md` | Mục 1.3 ở trạng thái `[ ]`, Phase 1 có 6 mục đạt | Đánh dấu `[x]` mục 1.3 kèm ngày `2026-12-21` và bằng chứng thực tế; cập nhật tổng quan Phase 1 lên 7 mục đạt. |
| MODIFY | `docs/learn.md` | Có 8 mục kiến thức (tới mục 1.6) | Bổ sung mục 9 giải thích chi tiết cơ chế volume `pgdata`, phân tách test tự động với chu kỳ `down`/`up` và so sánh cũ vs mới cho mục 1.3. |
| MODIFY | `docs/quy_tac.md` | Bảng tổng quan mục 10 để `Docker`, `PostgreSQL schema`, `SQLAlchemy / Alembic` là `Chưa xác minh` và `Automated tests` là `Một phần` | Cập nhật trạng thái đã xác minh thực tế cho `Backend FastAPI`, `PostgreSQL schema`, `SQLAlchemy / Alembic`, `Docker` và `Automated tests` (`21/21` backend, `8/8` Node). |
| MODIFY | `docs/update.md` | Mục mới nhất là 1.6 | Thêm mục nhật ký `[2026-12-21]` cho mục 1.3. |

### 3. Tác động kỹ thuật
- Frontend: Không ảnh hưởng mã nguồn; `node --test frontend/src/lib/api.test.mjs` vẫn đạt `8/8`.
- Backend/API: Không thay đổi route, schema hay handler; toàn bộ 15 test API đạt và 6 test tích hợp DB đạt (`21/21`).
- Database/migration: Không thêm/sửa bảng ứng dụng hay revision mới; đã chạy thực tế `alembic upgrade head` đạt `3d165599b720 (head)` và `test_migrations.py` xác nhận nâng/hạ 2 chiều trên schema cô lập. Đã kiểm chứng bảng tạm `_verify_1_3_volume` giữ nguyên dòng dữ liệu qua `docker compose down` -> `docker compose up -d --wait`, sau đó xóa bảng tạm và xóa sạch volume thử nghiệm bằng `docker compose down -v`.
- Thuật toán/AI: Không ảnh hưởng.
- Nguồn dữ liệu: Không ảnh hưởng.
- Cấu hình/deployment: Giữ nguyên `docker-compose.yml` và `.env.example` đã đạt chuẩn (`docker compose config --quiet` OK); không tạo `.env`, không lưu mật khẩu vào file hay log (mật khẩu tạm chỉ tồn tại trong bộ nhớ phiên chạy và đã gỡ).
- Tương thích ngược: Hoàn toàn tương thích ngược.

### 4. File bị ảnh hưởng
- `backend/tests/integration/test_postgres_compose.py`
- `README.md`
- `docs/endfield_ai_team_builder_v3.md`
- `docs/learn.md`
- `docs/quy_tac.md`
- `docs/update.md`

### 5. Kiểm thử và xác minh
- Lệnh đã chạy (dùng mật khẩu tạm trong bộ nhớ phiên PowerShell, gỡ sau khi xong):
  - `docker compose config --quiet` → **OK**.
  - `docker compose up -d --wait` & `docker compose ps` → `a9e-db-1` (`postgres:17-alpine`) trạng thái `Up 5 seconds (healthy)`, cổng `127.0.0.1:5432->5432/tcp`.
  - Chu kỳ giữ dữ liệu volume `pgdata`: tạo `_verify_1_3_volume`, `INSERT` giá trị `persisted-across-restart` → `docker compose down` (volume `a9e_pgdata` còn nguyên) → `docker compose up -d --wait` → truy vấn trả về đúng `persisted-across-restart` → `DROP TABLE _verify_1_3_volume`.
  - `alembic upgrade head` & `alembic current` → `3d165599b720 (head)`.
  - `pytest -v tests/integration/test_postgres_compose.py` → **3 passed in 0.73s**.
  - `pytest -v tests/integration/test_database.py tests/integration/test_migrations.py tests/integration/test_health_recovery.py` → **3 passed in 1.10s**.
  - `pytest -v` (toàn bộ backend) → **21 passed in 1.12s** (0 failed, 0 skipped).
  - `node --test frontend/src/lib/api.test.mjs` → **8 passed** (0 failed, 0 skipped; còn cảnh báo `MODULE_TYPELESS_PACKAGE_JSON` có sẵn).
  - `docker compose down -v` & `docker volume ls --filter name=a9e` → volume `a9e_pgdata` đã xóa sạch (tránh lưu lại mật khẩu tạm trong volume cục bộ).
- Nội dung chưa kiểm chứng: Không chạy `npm run build`/`npm run lint` frontend vì không sửa mã frontend; chưa dựng trên máy sạch khác (thuộc phạm vi mục `1.10`).

### 6. Rủi ro và lưu ý
- Sau khi hoàn tất kiểm chứng, volume thử nghiệm `a9e_pgdata` đã được dọn bằng `docker compose down -v` để người vận hành tự khởi tạo bằng mật khẩu riêng khi dùng thực tế.
- Giữ nguyên các thay đổi cục bộ ngoài phạm vi mục `1.3` (`.gitignore`, `AGENTS.md`, `.agents/`, các file cũ đã xóa cục bộ) và không đưa vào commit chức năng này.

### 7. Tài liệu học liên quan
- `docs/quy_tac.md` — Giai đoạn 5: Database & SQL; Giai đoạn 6: SQLAlchemy 2 và Alembic; Giai đoạn 10: Docker, kiểm thử và triển khai.
- `docs/learn.md` — Mục 1 (Docker Compose & PostgreSQL) và Mục 9 (Kiểm chứng độ bền volume PostgreSQL và kết nối qua Docker Compose — mục 1.3).

### 8. Việc còn lại
- [ ] Tiếp tục dứt điểm các mục còn mở của Phase 1 (`1.1`, `1.2` người phụ trách duyệt D1, `1.10`) hoặc chuyển sang `B.1` / `2.1` theo lựa chọn của người phụ trách.

<a id="kiem-thu-loi"></a>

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

**Thay đổi.** Mục 9 của v3 hiện chứa 100 việc, gồm 82 MVP và 18 nâng cao. Mỗi hàng có mã, phụ thuộc, file gợi ý và tiêu chí nghiệm thu. [Quy tắc cho AI](../../AGENTS.md) yêu cầu viết thêm một mục vào nhật ký này khi có thay đổi và đưa vào cùng commit. Không cần tạo bản sao nhật ký cho từng Phase.

**Cách đọc một phụ thuộc.** Tìm [1.9](backlog_chuc_nang.md#phase-1) rồi lần ngược về 1.8 và 1.5. Mục 1.8 cung cấp giao diện Next.js. Mục 1.5 cung cấp dữ liệu trạng thái. Mục 1.9 ghép hai phần lại. Mục 1.10 dùng kết quả đó để kiểm tra hướng dẫn cài đặt trên máy sạch. Vì mỗi mục kiểm tra một điều khác nhau, có thể hoàn thành 1.9 trong khi 1.10 còn mở.

**Bài học về đánh giá thuật toán.** Các mục [7.4–7.6](backlog_chuc_nang.md#phase-7) cùng dùng một bộ ca để so sánh công bằng. Đây là kế hoạch học, chưa có kết quả thực nghiệm.

| Câu hỏi | Thử nghiệm | Cách đọc kết quả |
|---|---|---|
| Code có tính đúng quy tắc không? | Tính tay 3 ca trước khi viết code rồi mở rộng lên ít nhất 15 ca có đáp án kỳ vọng. | Nếu thứ hạng lệch, so sánh từng điểm R, S, C, O, P và tiêu chí phụ. |
| Thứ hạng có nhạy với trọng số không? | Giữ nguyên đội và dữ liệu, thay từng trọng số ±20% so với gốc. | Đếm số đội đổi thứ hạng. Đội hạng nhất giữ nguyên vẫn có thể che mất biến động ở hạng dưới. |
| Một thành phần đóng góp gì? | Từ cấu hình gốc, lần lượt tắt riêng S, O hoặc P. | Nếu bỏ S làm đổi đội đứng đầu, xem lại cặp hiệu ứng nào tạo chênh lệch. Một ca giữ nguyên hạng chưa đủ để kết luận S vô ích. |

**Tự kiểm tra.** Từ thư mục gốc, chạy `git log --oneline -- docs/update.md`, sau đó dùng `git show --stat <mã-commit>` để tìm các file thay đổi cùng một bài học. Với các lần chuyển đường dẫn có thể dùng `git log --follow -- docs/endfield_ai_team_builder_v3.md`.

**Kiểm chứng trong lần này.** Đối chiếu các mã với backlog gốc và lịch sử Git. Năm mục Phase 1 có bằng chứng hoàn thành. Các mục 1.1, 1.2, 1.3, 1.6 và 1.10 còn mở vì lý do ghi tại bảng Phase 1. Lần này chỉ cập nhật tài liệu và quy tắc làm việc, chưa triển khai chức năng mới.

## 2026-12-21 · Học lại Phase 1 · Từ nút “Kiểm tra lại” đến PostgreSQL

**Câu hỏi.** PostgreSQL đang tắt thì tại sao trang chủ vẫn mở được và còn biết FastAPI đang chạy?

Trước khi có Health API, FastAPI thử kết nối ngay lúc khởi động. Từ commit `a39a1f7`, [database_lifespan](../../backend/app/core/database.py) chuẩn bị bộ tạo phiên truy vấn. SQLAlchemy đợi đến khi có truy vấn mới cần kết nối thực. Nhờ đó FastAPI vẫn có thể nhận yêu cầu khi database chưa sẵn sàng. Commit `a6f1e57` đưa kết quả lên trang chủ.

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

1. [RefreshButton.tsx](../../frontend/src/components/ui/RefreshButton.tsx) chạy trong trình duyệt. `router.refresh()` yêu cầu Next.js dựng lại phần dữ liệu phía server. Nút tạm bị khóa trong lúc chờ.
2. [page.tsx](../../frontend/src/app/page.tsx) gọi `getHealth()` sau khi nhận yêu cầu. [api.ts](../../frontend/src/lib/api.ts) đọc `BACKEND_URL` ở server, bỏ qua cache và giới hạn thời gian chờ 7 giây. Vì vậy trong tab Network của trình duyệt, bạn có thể thấy yêu cầu tới Next.js mà không thấy cuộc gọi trực tiếp tới FastAPI.
3. [main.py](../../backend/app/main.py) gắn tiền tố `/api/v1` vào [route /health](../../backend/app/api/v1/health.py). FastAPI cấp một phiên SQLAlchemy qua `Depends(get_session)`. Phiên này được đóng khi yêu cầu kết thúc.
4. [Service](../../backend/app/services/health.py) gọi [repository](../../backend/app/repositories/health.py). Repository hỏi PostgreSQL bằng `SELECT 1`. Service chuyển lỗi SQLAlchemy thành kết quả thất bại. Route chọn mã HTTP và [schema phản hồi](../../backend/app/schemas/health.py).
5. [Trang chủ](../../frontend/src/app/page.tsx) hiển thị trạng thái theo [hợp đồng Health API](../health.md). Lần kiểm tra tiếp theo có thể thành công khi DB hoạt động trở lại. `pool_pre_ping` giúp kiểm tra kết nối cũ trước khi dùng lại.

### Tự kiểm tra từ thư mục gốc

Chạy `node --test frontend/src/lib/api.test.mjs`. Mở [các test](../../frontend/src/lib/api.test.mjs) và tìm chỗ thay thế `fetch` bằng phản hồi giả lập. Dự đoán kết quả trước khi đọc từng lệnh `assert`.

| Dữ kiện | FastAPI | PostgreSQL | Vì sao |
|---|---|---|---|
| 200 đúng hợp đồng | Hoạt động | Hoạt động | Truy vấn vừa thành công. |
| 503 có mã `DATABASE_UNAVAILABLE` và đúng cấu trúc | Hoạt động | Mất kết nối | Backend trả lời được, truy vấn thất bại. |
| Lỗi mạng hoặc quá 7 giây | Mất kết nối hoặc quá hạn | Chưa xác định | Không nhận được bằng chứng về DB. |
| 503 sai cấu trúc hoặc JSON hỏng | Chưa xác định | Chưa xác định | Mã HTTP riêng lẻ không đủ để xác định thành phần lỗi. |

**Kết quả.** Đã chạy lại 8/8 test Node thành công. Node 24.19.0 cảnh báo nhận diện ES module nhưng vẫn import được TypeScript. Các test này kiểm tra cách giao diện hiểu phản hồi giả lập. Để xem cách kiểm tra với PostgreSQL thật, đọc [test phục hồi](../../backend/tests/integration/test_health_recovery.py). Lần thay đổi tài liệu này không chạy lại PostgreSQL hay toàn bộ backend.

**Giới hạn.** `SELECT 1` chứng minh DB trả lời truy vấn đơn giản. Nó chưa chứng minh đã có bảng nhân vật, dữ liệu hợp lệ hay migration mới nhất. [Test Alembic](../../backend/tests/integration/test_migrations.py) kiểm tra riêng việc nâng và hạ phiên bản.
