# Quy tắc cấu trúc dự án và làm việc với AI

Áp dụng cho người phát triển và công cụ AI hỗ trợ [Arknights: Endfield AI Team Builder v3.0](./endfield_ai_team_builder_v3.md).

**Cách dùng.** Trước khi nhận một chức năng, kiểm tra phạm vi và tiêu chí ở [phần 10](#chuc-nang). Nếu thiếu thông tin, áp dụng [phần 11](#hoi). Khi cần tạo file, tra [bản đồ thư mục](#thu-muc), kiểm tra chiều phụ thuộc và điền [phiếu tạo file](#phieu). Kết thúc bằng báo cáo có bằng chứng rồi dừng.

| Tra cứu | Nội dung |
|---|---|
| Tổ chức dự án | [1. Nguyên tắc](#nguyen-tac) · [2. Thư mục](#thu-muc) · [3. Phụ thuộc](#phu-thuoc) |
| Tạo và kiểm tra file | [4. Quy trình](#tao-file) · [5. Tra nhanh](#tra-nhanh) · [6. Đặt tên](#dat-ten) · [7. Phiếu kiểm tra](#phieu) · [8. Lỗi thường gặp](#loi) |
| Làm việc với AI | [9. Công cụ hỗ trợ](#cong-cu) · [10. Một chức năng mỗi lần](#chuc-nang) · [11. Khi nào cần hỏi](#hoi) |
| Hướng dẫn rút gọn | [Mẫu cho AGENTS.md](#tom-tat) |

<a id="nguyen-tac"></a>

## PHẦN 1. NGUYÊN TẮC CHUNG

1. Mỗi file chỉ có một nơi đúng. Nếu không xác định được nơi đúng, dừng lại và hỏi, không đoán.
2. Mỗi thư mục có một trách nhiệm duy nhất, ghi ở Phần 2.
3. Kiểm tra trước, tạo sau. Trước khi tạo file mới phải xem thư mục đích và tìm file đã có chức năng tương tự (Phần 4).
4. Không tạo thư mục mới nếu chưa được người phụ trách đồng ý. Thêm thư mục mới phải cập nhật Phần 2.
5. Không đặt file tạm, bản nháp, sao lưu (`*_old`, `*_copy`, `*_v2`, `final_final`) vào cây mã nguồn. Dùng Git để lưu lịch sử.
6. Không bao giờ tạo hoặc commit: `.env`, khóa API, mật khẩu, cookie, token, dữ liệu cá nhân của người chơi.
7. Phụ thuộc đi một chiều (Phần 3). Không import ngược tầng.
8. Chỉ thực hiện một chức năng trong phạm vi đã giao. Không tự chuyển sang chức năng tiếp theo.
9. Khi được phép di chuyển file đã được Git theo dõi, dùng `git mv` và cập nhật import, tài liệu trong cùng commit. AI chỉ xóa file khi người phụ trách đã xác nhận.

<a id="thu-muc"></a>

## PHẦN 2. BẢN ĐỒ THƯ MỤC

Đã tạo khung thư mục theo đặc tả v3. Các bảng dưới đây quy định nơi đặt file khi triển khai. Chỉ tạo thêm thư mục khi có nhu cầu đã được duyệt, tránh dựng thư mục rỗng và cập nhật bản đồ khi trách nhiệm thay đổi.

### 2.1 Thư mục gốc

| Đường dẫn | Được đặt | Không được đặt |
|---|---|---|
| `/` (gốc) | `README.md`, `AGENTS.md`, `docker-compose.yml`, `.env.example`, `.gitignore`, cấu hình toàn repo | Mã nguồn, dữ liệu, tài liệu dài, file tạm |
| `frontend/` | Toàn bộ ứng dụng Next.js | Mã Python, dữ liệu game |
| `backend/` | Toàn bộ ứng dụng FastAPI | Mã TypeScript, tài liệu dự án |
| `data/` | Dữ liệu đầu vào cho import (mục 2.4) | Mã nguồn, kết quả tạm |
| `docs/` | Tài liệu dự án (mục 2.5) | Mã nguồn, dữ liệu |
| `scripts/` | Script tiện ích chạy tay | Logic nghiệp vụ dùng trong ứng dụng |
| `.github/` | Workflow CI trong `workflows/`, mẫu issue/PR | Mã ứng dụng |

### 2.2 Backend: `backend/app/`

| Đường dẫn | Trách nhiệm | Được đặt | Không được đặt |
|---|---|---|---|
| `main.py` | Khởi tạo ứng dụng FastAPI | Tạo app, đăng ký router, middleware | Logic nghiệp vụ, truy vấn DB |
| `core/` | Hạ tầng dùng chung | `config.py`, `database.py`, `logging.py`, `security.py` | Logic nghiệp vụ, model |
| `models/` | Bảng SQLAlchemy | Một file cho mỗi nhóm bảng (ví dụ `operator.py`, `skill.py`, `roster.py`) | Pydantic schema, truy vấn, logic |
| `schemas/` | Pydantic cho request/response | Lớp kiểm tra đầu vào và đầu ra | Model SQLAlchemy, logic |
| `repositories/` | Truy vấn và ghi DB | Hàm đọc/ghi theo thực thể | Logic tính điểm, gọi HTTP ngoài |
| `services/` | Điều phối nghiệp vụ | Gọi repository, thuật toán, giải thích | Truy vấn SQL thô, định nghĩa route |
| `algorithms/` | Tính điểm, synergy, tối ưu | Hàm thuần: `roles.py`, `synergy.py`, `team_scoring.py`, `optimizer.py` | Import SQLAlchemy, httpx, LLM, đọc file, truy cập mạng |
| `explanation/` | Giải thích kết quả | `templates.py`, `llm_client.py`, `validator.py` | Tính điểm, truy vấn DB |
| `integrations/official/` | Adapter nguồn chính thức | `base.py` (interface), `adapter.py` (để `NotImplemented` có chủ đích), mock | Logic chấm điểm, ghi DB trực tiếp |
| `importers/` | Nhập dữ liệu từ file | Đọc file, kiểm tra, chuẩn hóa, gọi repository | Route, thuật toán |
| `api/v1/` | Route HTTP | Một file route cho mỗi nhóm: `operators.py`, `roster.py`, `teams.py`, `sync.py`... | Logic nghiệp vụ, truy vấn DB |

### 2.3 Backend ngoài `app/`

| Đường dẫn | Được đặt | Không được đặt |
|---|---|---|
| `backend/alembic/versions/` | Revision migration do Alembic sinh | Sửa tay revision đã áp dụng |
| `backend/config/` | `weights.yaml`, `goals.yaml` | Bí mật, dữ liệu game |
| `backend/tests/unit/` | Test không cần DB hay mạng, phản chiếu cấu trúc `app/` | Test cần DB |
| `backend/tests/integration/` | Test dùng PostgreSQL thật | Test thuần logic |
| `backend/tests/api/` | Test hợp đồng endpoint | Test thuật toán |
| `backend/tests/fixtures/` | Dữ liệu và factory dùng cho test | Dữ liệu seed của ứng dụng |
| `backend/requirements.txt` | Phụ thuộc có ghim phiên bản | |
| `backend/.venv/` | Môi trường Python cục bộ, đã loại khỏi Git | Mã nguồn và cấu hình dùng chung |
| `backend/pytest.ini` | Cấu hình tìm test và đường dẫn import khi chạy pytest | Logic kiểm thử |

### 2.4 Dữ liệu: `data/`

| Đường dẫn | Được đặt | Ghi chú |
|---|---|---|
| `data/seed/` | Dữ liệu mẫu cho phát triển | Mọi bản ghi gắn vào phiên bản `is_sample = true`. Tên nhân vật dạng `Sample Operator 01` |
| `data/imports/` | File dữ liệu thật đã xác minh nguồn, chờ nhập | Mỗi file kèm tệp siêu dữ liệu: nguồn, URL, ngày lấy, điều khoản. Không commit file chưa rõ quyền sử dụng |
| `data/schemas/` | JSON Schema mô tả định dạng file nhập | Dùng chung cho importer và tài liệu |

### 2.5 Tài liệu: `docs/`

| File | Nội dung |
|---|---|
| `architecture.md` | Kiến trúc, sơ đồ |
| `database-schema.md` | Schema chi tiết |
| `data-source.md` | Bảng xác minh nguồn dữ liệu |
| `evaluation-report.md` | Kết quả benchmark, golden cases, độ nhạy, ablation |
| `project-structure.md` | Vị trí dự kiến của tài liệu quy tắc hợp nhất |
| `phase-plan.md` | Kế hoạch 12 tuần |
| `learning-path.md` | Lộ trình học |
| `backlog.md` | Danh sách chức năng và trạng thái nếu áp dụng mục 9 |
| `decisions/` | Mỗi quyết định thiết kế một file ngắn `NNNN-ten-quyet-dinh.md` |

### 2.6 Frontend: `frontend/src/`

| Đường dẫn | Được đặt | Không được đặt |
|---|---|---|
| `app/` | Route và trang theo App Router: `operators/`, `roster/`, `teams/`, `builds/`, `settings/` | Thành phần dùng lại ở nhiều trang, logic gọi API |
| `components/layout/` | Khung trang, thanh điều hướng | Logic nghiệp vụ |
| `components/operators/`, `components/teams/`, `components/roster/` | Thành phần theo chức năng | Thành phần dùng chung toàn app |
| `components/ui/` | Thành phần nền tảng dùng chung (nút, bảng, thẻ cảnh báo) | Thành phần gắn với một chức năng |
| `lib/api.ts` | Client gọi backend | Thành phần giao diện |
| `lib/hooks/` | Hook TanStack Query theo chức năng | JSX |
| `lib/utils.ts` | Hàm tiện ích thuần | Gọi API |
| `types/` | Kiểu TypeScript dùng chung, khớp schema backend | Logic |

<a id="phu-thuoc"></a>

## PHẦN 3. QUY TẮC PHỤ THUỘC GIỮA CÁC TẦNG

Chiều gọi hợp lệ (trái gọi phải):

```text
api -> services -> repositories -> models
api -> schemas
services -> algorithms
services -> explanation
services -> integrations
importers -> repositories
```

Cấm:
- `algorithms/` import từ `models/`, `repositories/`, `services/`, `api/`, `httpx`, `sqlalchemy`. Hàm nhận dữ liệu thuần và trả kết quả.
- `repositories/` gọi `algorithms/` hoặc `explanation/`.
- `api/` truy vấn DB hoặc tính điểm trực tiếp.
- `models/` import `schemas/`.
- `explanation/` ghi vào DB hoặc tính điểm.
- Frontend chứa hằng số, công thức tính điểm hoặc dữ liệu game nhúng cứng.

<a id="tao-file"></a>

## PHẦN 4. QUY TRÌNH BẮT BUỘC KHI TẠO FILE MỚI

Áp dụng cho người và AI. Thực hiện theo thứ tự, không bỏ bước.

### Bước 1. Xác định loại file

Dùng bảng quyết định ở Phần 5 để tìm thư mục đích.

### Bước 2. Xem thư mục đích

Liệt kê nội dung thư mục đích và thư mục cha. Ghi nhận quy ước đặt tên và cách tổ chức hiện có, rồi theo đúng quy ước đó.

### Bước 3. Tìm file đã có

Tìm trong repo theo tên, theo chức năng và theo hàm/lớp cùng nghĩa. Nếu đã có file phù hợp, sửa file đó thay vì tạo mới.

### Bước 4. Kiểm tra quy tắc

- Thư mục đích có cho phép loại file này không (Phần 2)?
- File có vi phạm chiều phụ thuộc không (Phần 3)?
- Tên file có đúng quy ước không (Phần 6)?
- File có chứa bí mật hoặc dữ liệu không rõ nguồn không?

### Bước 5. Xử lý khi không chắc chắn

Nếu có hai thư mục đích có thể đúng, hoặc không có thư mục nào khớp, **dừng và hỏi** người phụ trách, nêu rõ hai phương án. Không tạo thư mục mới để "cho tiện".

### Bước 6. Tạo file và đồng bộ liên quan

- Tạo file ở đúng đường dẫn.
- Nếu là route mới: đăng ký trong `main.py` hoặc router tổng.
- Nếu là model mới: tạo migration Alembic.
- Nếu là schema, route hoặc hàm công khai mới: thêm test tương ứng đúng thư mục `tests/` (Phần 2.3).
- Nếu thay đổi hợp đồng API hoặc schema DB: cập nhật `docs/`.
- Nếu thêm thư mục hoặc thay đổi trách nhiệm: cập nhật tài liệu này.

### Bước 7. Báo cáo

Ghi đường dẫn, lý do chọn thư mục và các điểm chưa chắc chắn vào báo cáo chung ở mục 10.5.

<a id="tra-nhanh"></a>

## PHẦN 5. BẢNG QUYẾT ĐỊNH: LOẠI FILE -> THƯ MỤC

| Việc cần làm | Đặt vào |
|---|---|
| Thêm bảng DB | `backend/app/models/` + revision trong `backend/alembic/versions/` |
| Thêm kiểu dữ liệu request/response | `backend/app/schemas/` |
| Thêm truy vấn DB | `backend/app/repositories/` |
| Thêm quy trình nghiệp vụ | `backend/app/services/` |
| Thêm công thức, quy tắc tính điểm, tối ưu | `backend/app/algorithms/` |
| Thêm mẫu lời giải thích hoặc kiểm tra đầu ra LLM | `backend/app/explanation/` |
| Thêm endpoint | `backend/app/api/v1/` |
| Thêm định dạng file nhập hoặc bộ kiểm tra dữ liệu | `backend/app/importers/` |
| Thêm tham số trọng số hoặc mục tiêu | `backend/config/` |
| Thêm dữ liệu mẫu | `data/seed/` |
| Thêm dữ liệu thật đã xác minh | `data/imports/` kèm siêu dữ liệu nguồn |
| Thêm test không cần DB | `backend/tests/unit/` (cùng đường dẫn con với file được test) |
| Thêm test cần DB | `backend/tests/integration/` |
| Thêm test endpoint | `backend/tests/api/` |
| Thêm trang giao diện | `frontend/src/app/<tên-route>/` |
| Thêm thành phần giao diện theo chức năng | `frontend/src/components/<chức-năng>/` |
| Thêm thành phần dùng chung | `frontend/src/components/ui/` |
| Thêm hook gọi API | `frontend/src/lib/hooks/` |
| Thêm kiểu TypeScript dùng chung | `frontend/src/types/` |
| Thêm tài liệu thiết kế | `docs/` |
| Ghi quyết định thiết kế | `docs/decisions/` |
| Thêm script chạy tay | `scripts/` |
| Thêm workflow CI | `.github/workflows/` |

<a id="dat-ten"></a>

## PHẦN 6. QUY ƯỚC ĐẶT TÊN

- Python: file và thư mục `snake_case`. Lớp `PascalCase`. Hàm và biến `snake_case`.
- Test Python: `test_<tên_file_được_test>.py`, đặt trong thư mục con của `tests/` phản chiếu `app/` (ví dụ `app/algorithms/synergy.py` -> `tests/unit/algorithms/test_synergy.py`).
- TypeScript: thành phần React `PascalCase.tsx` (ví dụ `OperatorCard.tsx`). Hook `useXxx.ts`. Tiện ích `camelCase.ts`.
- Thư mục route Next.js: chữ thường, ngăn cách bằng dấu gạch ngang.
- Migration: dùng thông điệp ngắn, mô tả thay đổi, do Alembic sinh tên.
- Tài liệu: `kebab-case.md`.
- Mã phiên bản dữ liệu và `external_id`: không dấu cách, không ký tự đặc biệt.
- Cấm các hậu tố `_old`, `_new`, `_copy`, `_backup`, `_final`, `_tmp`, `v2` trong tên file nguồn.

<a id="phieu"></a>

## PHẦN 7. PHIẾU KIỂM TRA TRƯỚC KHI TẠO FILE (điền cho từng file mới)

```text
PHIẾU TẠO FILE MỚI

1. Tên và đường dẫn dự kiến:   ______________________________
2. Mục đích của file:          ______________________________
3. Loại file (theo Phần 5):    ______________________________
4. Thư mục đích đúng theo Phần 2?                [ ] Có  [ ] Không chắc -> hỏi
5. Đã xem nội dung thư mục đích?                 [ ] Rồi
6. Đã tìm file hoặc hàm có chức năng tương tự?   [ ] Rồi  Kết quả: ____________
   Nếu đã có: sửa file cũ thay vì tạo mới.       [ ] Đã xử lý
7. Chiều phụ thuộc đúng (Phần 3)?                [ ] Đúng
8. Tên đúng quy ước (Phần 6)?                    [ ] Đúng
9. Không chứa bí mật, dữ liệu cá nhân, dữ liệu không rõ nguồn? [ ] Đúng
10. Cần đồng bộ thêm:
    [ ] Đăng ký route    [ ] Migration    [ ] Test    [ ] Cập nhật docs
11. Quyết định: [ ] Tạo    [ ] Hỏi người phụ trách    [ ] Không tạo (dùng file cũ)
```

<a id="loi"></a>

## PHẦN 8. CÁC LỖI ĐẶT FILE THƯỜNG GẶP (kiểm tra trước khi hoàn thành)

- Công thức tính điểm nằm trong `services/` hoặc `api/` thay vì `algorithms/`.
- Truy vấn DB nằm trong `api/` hoặc `services/` thay vì `repositories/`.
- Test cần DB đặt trong `tests/unit/`.
- Dữ liệu mẫu và dữ liệu thật đặt chung thư mục.
- File cấu hình trọng số hoặc mục tiêu nằm trong mã nguồn.
- Thành phần dùng chung đặt trong `components/<chức-năng>/`.
- Hằng số chấm điểm hoặc dữ liệu game nhúng cứng ở frontend.
- Script chạy tay đặt vào `backend/app/`.
- Tài liệu đặt cạnh mã nguồn thay vì trong `docs/`.
- Mô hình mới được tạo nhưng thiếu migration hoặc thiếu test.

<a id="cong-cu"></a>

## PHẦN 9. GỢI Ý HỖ TRỢ QUY TRÌNH

Các mục sau là đề xuất triển khai. Ưu tiên ba mục đầu trong tuần 1 khi được giao.

1. **Kiểm tra cấu trúc.** Dùng `scripts/check_structure.py` trong CI và trước commit để phát hiện đường dẫn sai, hậu tố bị cấm, import trái tầng và `.env` được Git theo dõi. Có thể đối chiếu file thay đổi với danh sách được phép của từng chức năng.
2. **Kiểm tra trước commit.** Dùng `pre-commit` chạy script cùng Ruff, ESLint và Prettier.
3. **Kiểm tra import.** Khai báo các giới hạn ở phần 3 bằng `import-linter`.
4. **Theo dõi công việc.** Ghi mã FR, tên và trạng thái vào `docs/backlog.md`. Người phụ trách chọn việc tiếp theo. Có thể dùng một nhánh và một commit hoặc PR cho từng chức năng, ví dụ `feat/fr-03-roster-crud`.
5. **Viết test trước.** Chuyển tiêu chí nghiệm thu thành test có thể chạy độc lập.
6. **Lưu quyết định.** Ghi bối cảnh, lựa chọn đã xác nhận và lý do vào `docs/decisions/` để dùng lại cho các lần sau.
7. **Rà soát thay đổi.** Mẫu `.github/pull_request_template.md` nên có ô kiểm tra phiếu tạo file, tài liệu, test và bí mật. Đối chiếu báo cáo với `git status` và `git diff --stat` trước khi chấp nhận.
8. **Kiểm tra quyền sử dụng.** Nếu quyền với dữ liệu thật chưa rõ, loại file khỏi Git bằng `.gitignore`. Chỉ lưu siêu dữ liệu và hướng dẫn tái tạo được phép chia sẻ.

<a id="chuc-nang"></a>

## PHẦN 10. MỖI LẦN CHỈ MỘT CHỨC NĂNG

### 10.1 Định nghĩa "một chức năng"

Một chức năng là một đơn vị công việc có thể kiểm chứng độc lập, thỏa cả ba điều kiện:

1. Tương ứng với **một** mã yêu cầu trong đặc tả (ví dụ FR-03) hoặc một phần nhỏ của nó đã được người phụ trách chia sẵn.
2. Có **tiêu chí hoàn thành** viết ra từ trước (Phần 10.3).
3. Có thể chạy kiểm thử riêng cho nó, và các test cũ vẫn đạt.

Ví dụ hợp lệ: "API `GET /operators` có tìm kiếm và phân trang, kèm test". Ví dụ không hợp lệ: "làm xong catalog nhân vật" (nhiều chức năng), "làm backend" (quá rộng), "sửa vài chỗ cho gọn" (không có tiêu chí).

Giới hạn kích thước gợi ý: không quá khoảng 5 file thay đổi và 300 dòng thay đổi (không tính test, migration sinh tự động). Nếu vượt, **dừng và đề nghị chia nhỏ**, không tự chia rồi làm tiếp.

### 10.2 Quy trình bắt buộc

| Bước | Việc cần làm |
|---|---|
| 1. Đọc | Đối chiếu yêu cầu với đặc tả, tài liệu liên quan và tiêu chí hoàn thành ở mục 10.3. |
| 2. Nêu phạm vi | Nêu việc sẽ làm, phần ngoài phạm vi và đường dẫn dự kiến tạo hoặc sửa. |
| 3. Kiểm tra | Thực hiện bước 1–4 của phần 4. Điền phiếu ở phần 7 cho từng file mới. |
| 4. Xử lý điểm chưa rõ | Áp dụng phần 11. Nếu phạm vi đã rõ và đủ thông tin, tiếp tục ngay. |
| 5. Thực hiện | Chỉ sửa phần đã giao, đồng bộ các thay đổi liên quan theo bước 6 của phần 4 và viết test cho chức năng. |
| 6. Chạy test | Chạy test riêng và toàn bộ test hiện có. Ghi kết quả thực tế, kể cả phần lỗi hoặc chưa chạy. |
| 7. Báo cáo | Dùng mẫu ở mục 10.5. Nếu chức năng đã có hoặc yêu cầu bất khả thi, nêu rõ lý do không thay đổi file. |
| 8. Dừng | Chờ người phụ trách giao chức năng tiếp theo. |

### 10.3 Mẫu yêu cầu chức năng

Người phụ trách điền các trường bắt buộc. Khi thiếu thông tin cần thiết, áp dụng mục 11.3 trước khi triển khai.

```text
YÊU CẦU CHỨC NĂNG

Mã yêu cầu (FR/US):          ______________________   [bắt buộc]
Tên chức năng:                ______________________   [bắt buộc]
Mục tiêu (1-2 câu):           ______________________   [bắt buộc]

Được phép tạo/sửa (đường dẫn hoặc thư mục):
  - ______________________________________________   [bắt buộc]
Không được động tới:
  - ______________________________________________

Đầu vào / đầu ra mong muốn (ví dụ request, response):
  ______________________________________________

Quyết định đã chốt (AI phải theo, không đổi):
  - ______________________________________________

Tiêu chí hoàn thành (kiểm chứng được):
  [ ] ______________________________________________   [bắt buộc, ít nhất 1]
  [ ] ______________________________________________

Ngoài phạm vi (không làm):
  - ______________________________________________

Phụ thuộc đã có sẵn (file, bảng, API):
  - ______________________________________________
```

### 10.4 Những việc bị cấm trong lúc làm một chức năng

- Làm thêm chức năng khác, dù "tiện tay" hoặc "chỉ vài dòng".
- Refactor, đổi tên, di chuyển file ngoài phạm vi được phép.
- Sửa schema DB hoặc tạo migration không thuộc chức năng.
- Thêm thư viện phụ thuộc mới khi chưa được đồng ý.
- Sửa test cũ để cho test đạt. Test cũ hỏng phải được báo cáo, không được che.
- Tự mở rộng tiêu chí hoàn thành, hoặc tự hạ thấp tiêu chí để báo "xong".
- Tự đặt thêm dữ liệu mẫu, tên nhân vật, hiệu ứng ngoài những gì chức năng cần.
- Đề xuất rồi **tự làm** chức năng kế tiếp.

### 10.5 Mẫu báo cáo khi hoàn thành

```text
BÁO CÁO HOÀN THÀNH

Chức năng: <mã + tên>
Trạng thái: [ ] Hoàn thành  [ ] Hoàn thành một phần  [ ] Bị chặn

File đã tạo (đường dẫn đầy đủ và lý do chọn thư mục):
  - ...
File đã sửa:
  - ...

Tiêu chí hoàn thành:
  [x/ ] <tiêu chí 1>  -> bằng chứng: <test nào, lệnh nào>
  [x/ ] <tiêu chí 2>  -> ...

Kết quả test:
  - Test của chức năng: <đạt/không đạt, số lượng>
  - Toàn bộ test: <đạt/không đạt, số lượng>
  - Test không chạy được hoặc bị bỏ qua: <nêu rõ, hoặc "không có">

Điểm chưa chắc chắn hoặc giả định đã dùng:
  - <nêu rõ, hoặc "không có">

Việc phát hiện nhưng KHÔNG làm (ngoài phạm vi):
  - <nêu rõ, hoặc "không có">

Gợi ý chức năng kế tiếp (một dòng, chưa làm): ...
```

Quy tắc trung thực: báo "hoàn thành" chỉ khi mọi tiêu chí đã có bằng chứng. Test lỗi, bỏ qua hoặc chưa chạy phải ghi đúng như vậy.

<a id="hoi"></a>

## PHẦN 11. KHÔNG ĐOÁN: KHI NÀO PHẢI DỪNG VÀ HỎI

### 11.1 Nguyên tắc

Khi thiếu thông tin quyết định tính đúng đắn của công việc, nêu rõ điều còn thiếu và hỏi người phụ trách. Chỉ dùng các giá trị đã có căn cứ trong đặc tả, cấu hình hoặc quyết định đã được xác nhận.

### 11.2 Những thứ AI tuyệt đối không được tự bịa

- Dữ liệu game: tên nhân vật, chỉ số, kỹ năng, hiệu ứng, vai trò, kích thước đội, độ hiếm, nguyên tố. Chỉ dùng dữ liệu có nguồn trong `data/imports/` hoặc dữ liệu mẫu được gắn nhãn mẫu trong `data/seed/`.
- Endpoint, API, định dạng của nhà phát hành game hoặc nguồn bên thứ ba.
- Giá trị trọng số, ngưỡng, hằng số của thuật toán khi đặc tả chưa quy định (đặc tả ghi là "cấu hình" thì đọc từ `backend/config/`, không tự đặt).
- Điều khoản sử dụng, quyền tái sử dụng dữ liệu.
- Tên cột, tên bảng, tên route khác với đặc tả hiện hành.
- Kết quả chạy test, benchmark, số liệu đo. Chỉ báo số đã chạy thật.

### 11.3 Bảng quyết định: hỏi hay làm tiếp

| Tình huống | Hành động |
|---|---|
| Yêu cầu thiếu đầu vào/đầu ra hoặc tiêu chí hoàn thành | Hỏi, chưa làm |
| Đặc tả mâu thuẫn với yêu cầu hiện tại | Nêu rõ chỗ mâu thuẫn, hỏi theo hai phương án, chưa làm |
| Cần dữ liệu game không có trong repo | Dừng, báo thiếu dữ liệu nào, không tạo giả |
| Có hai cách làm hợp lệ, đặc tả không chọn | Hỏi, nêu ưu nhược mỗi cách |
| Phát hiện chức năng cần sửa lỗi ở phần khác | Ghi vào "việc phát hiện nhưng không làm", không sửa |
| Cần thêm thư viện hoặc thư mục mới | Hỏi, chưa làm |
| Test cũ hỏng trước khi bắt đầu | Báo, hỏi có tiếp tục không |
| Phạm vi vượt giới hạn kích thước (mục 10.1) | Đề nghị chia nhỏ, chưa làm |
| Chi tiết nhỏ, đặc tả đã nêu rõ hoặc theo quy ước sẵn có trong repo | Làm tiếp, ghi vào báo cáo nếu có giả định |

### 11.4 Cách đặt câu hỏi

Hỏi gọn, tối đa 3 câu mỗi lượt, mỗi câu nêu được các lựa chọn và hệ quả của từng lựa chọn. Câu hỏi nên có thể trả lời bằng một chữ cái hoặc một con số.

```text
CÂU HỎI TRƯỚC KHI LÀM

Chức năng: <mã + tên>

Câu 1: <nội dung>
  A) <phương án>  -> hệ quả: ...
  B) <phương án>  -> hệ quả: ...
  Khuyến nghị (nếu có): ...

Trong khi chờ trả lời tôi sẽ KHÔNG tạo hay sửa file nào.
```

### 11.5 Khi không có ai để hỏi

Chỉ áp dụng ngoại lệ này khi chạy không có người theo dõi. Trong phiên tương tác, nếu đã đặt câu hỏi thì chờ phản hồi theo mục 11.4.

1. Làm những phần **không phụ thuộc** vào điểm chưa rõ, nếu có và nằm trong phạm vi.
2. Ghi các câu hỏi còn mở vào đầu báo cáo (mục "Điểm chưa chắc chắn").
3. Đặt trạng thái "Hoàn thành một phần" hoặc "Bị chặn" rồi dừng.

<a id="tom-tat"></a>

## Phụ lục. Mẫu rút gọn cho `AGENTS.md`

Khi tổ chức repo theo bản đồ ở phần 2, đặt tài liệu đầy đủ tại `docs/project-structure.md` và cập nhật các liên kết tương đối. Có thể đặt hướng dẫn ngắn dưới khoảng 100 dòng tại `AGENTS.md` ở gốc hoặc `CLAUDE.md` nếu dùng Claude Code. Thêm lệnh test và lint đã xác minh khi dự án có cấu hình chạy.

```text
## Quy tắc làm việc
- Frontend ở frontend/src/, backend ở backend/app/, dữ liệu ở data/, tài liệu ở docs/.
- Route gọi service. Service gọi repository, thuật toán và lớp giải thích. Thuật toán là hàm thuần.
- Mỗi lần chỉ làm MỘT chức năng, đã được nêu rõ kèm tiêu chí hoàn thành. Xong thì báo cáo rồi DỪNG.
  Không tự làm chức năng kế tiếp, không refactor ngoài phạm vi, không thêm thư viện khi chưa được đồng ý.
- Trước khi tạo file: xem thư mục đích, tìm file đã có, đối chiếu tài liệu quy tắc hợp nhất của dự án.
  Không chắc nơi đặt thì hỏi, không tạo thư mục mới.
- KHÔNG ĐOÁN. Thiếu thông tin thì hỏi hoặc dừng. Không bịa dữ liệu game, endpoint, trọng số,
  điều khoản, kết quả test.
- Không sửa test cũ để cho đạt. Test hỏng thì báo.
- Kết thúc bằng báo cáo: file đã tạo/sửa, tiêu chí đã đạt kèm bằng chứng, test đã chạy,
  điểm chưa chắc chắn, việc phát hiện nhưng không làm.
```
