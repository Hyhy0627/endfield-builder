# Arknights: Endfield AI Team Builder

> **Tuyên bố công cụ không chính thức:** Đây là công cụ cộng đồng **không chính thức**, không trực thuộc, không được tài trợ hay xác nhận bởi Gryphline, Hypergryph hoặc SKPORT. Ứng dụng **không** yêu cầu tài khoản game, mật khẩu, cookie hay token, và chỉ sử dụng dữ liệu mẫu hoặc dữ liệu đã xác minh quyền sử dụng theo [sổ xác minh nguồn dữ liệu](docs/data-source.md).

Ứng dụng web gồm **Frontend Next.js**, **Backend FastAPI** (SQLAlchemy 2.0 + Psycopg 3 + Alembic) và **PostgreSQL 17** trên Docker Compose. FastAPI có thể khởi động ngay cả khi PostgreSQL chưa sẵn sàng; [Health API](docs/health.md) kiểm tra lại kết nối ở mỗi yêu cầu.

## Yêu cầu công cụ (Windows)

Cần **PowerShell 7.1+ (`pwsh`)**, Git, Docker Desktop đang chạy **Linux containers**, Python 3.13 và Node.js 24+ (kèm npm). Các ví dụ nhập mật khẩu dùng `Read-Host -MaskInput`, không dùng nguyên lệnh đó trên Windows PowerShell 5.1. Kiểm tra nhanh:

```powershell
$PSVersionTable.PSVersion
git --version
docker version
docker compose version
py -3.13 --version
node --version
npm --version
```

Xem [.env.example](.env.example) để biết danh sách biến môi trường mẫu. Không tạo hay commit bí mật vào Git.

## Lấy mã nguồn và chọn cách chạy

Clone vào một thư mục mới, chưa tồn tại; ví dụ dưới đây đặt tên thư mục là `a9e`:

```powershell
git clone --branch develop https://github.com/Hyhy0627/endfield-builder.git a9e
Set-Location a9e
git status --short --branch
```

Nếu đã có repo, mở PowerShell tại thư mục gốc chứa `docker-compose.yml`, `backend/`, `frontend/`. Không chạy lại lệnh clone vào thư mục đang làm việc. Chạy từng nhóm lệnh theo thứ tự; nếu một lệnh thất bại, xử lý lỗi trước khi tiếp tục.

| Mục đích | Hướng dẫn |
|---|---|
| Mở ứng dụng để phát triển, kiểm tra thủ công | [Dựng môi trường dev](#setup-dev) — cần hai terminal |
| Chỉ chạy E2E từ clone sạch | [Setup E2E](#setup-e2e) — một terminal; test tự dựng dịch vụ |
| Chạy lại sau khi đã cài đặt | [Lệnh hằng ngày](#daily-run) |
| Xem lỗi test, trace hoặc dọn stack test | [Kết quả và xử lý lỗi E2E](#e2e-results) |

Hai luồng dev và E2E dùng chung mã nguồn/dependency nhưng khác dịch vụ, cổng và volume. Chỉ chạy E2E thì không cần khởi động stack dev hoặc nhập mật khẩu DB dev.

<a id="setup-dev"></a>

## Dựng nhanh môi trường từ thư mục sạch (< 15 phút)

Mốc dưới 15 phút là tiêu chí nghiệm thu; ghi lại thời gian thực tế, kể cả bước tải dependency/image, thay vì mặc định mọi máy đều đạt.

### Bước 1. Khởi động PostgreSQL 17 bằng Docker Compose

Mở PowerShell tại thư mục gốc dự án. Mặc định, PostgreSQL 17 dùng database và tài khoản `endfield`, chỉ mở cổng cục bộ `127.0.0.1:5432` (nếu cổng bận, đặt `$env:POSTGRES_PORT = '5433'` trước khi chạy).

Nhập mật khẩu riêng cho lần khởi tạo đầu tiên (nhập ẩn trong phiên PowerShell, không cần ghi file `.env` hay lưu lịch sử lệnh; dùng lại cùng mật khẩu cho các lần kết nối sau):

```powershell
$env:POSTGRES_PASSWORD = Read-Host 'Mật khẩu PostgreSQL cục bộ' -MaskInput
docker compose config --quiet
docker compose up -d --wait
docker compose ps
docker compose exec -T db psql -U endfield -d endfield -c "SELECT 1;"
```

Xác nhận dịch vụ `db` có trạng thái `healthy` và câu truy vấn trả về `1`. Nếu mật khẩu trống khi khởi tạo lần đầu, image PostgreSQL sẽ từ chối khởi tạo.

### Bước 2. Thiết lập và chạy Backend FastAPI

Chạy trong **cùng phiên PowerShell ở Bước 1** (để giữ sẵn biến `$env:POSTGRES_PASSWORD` và `$env:POSTGRES_PORT` nếu có; backend không tự đọc file `.env`):

```powershell
Set-Location backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Mở [Health API](http://127.0.0.1:8000/api/v1/health), [Swagger UI](http://127.0.0.1:8000/docs) hoặc [OpenAPI JSON](http://127.0.0.1:8000/openapi.json). Nhấn `Ctrl+C` để dừng backend.

*(Để kiểm tra hành vi khi DB tắt, chỉ cần chạy riêng lệnh `uvicorn` ở trên khi PostgreSQL đang dừng — `/api/v1/health` sẽ trả `503` an toàn theo [docs/health.md](docs/health.md).)*

### Bước 3. Thiết lập và chạy Frontend Next.js

Mở **phiên PowerShell thứ 2** tại thư mục gốc dự án. Biến `BACKEND_URL` chỉ đọc ở phía server Next.js (mặc định `http://127.0.0.1:8000`, xem [.env.example](.env.example)):

```powershell
Set-Location frontend
npm ci
node --test src/lib/api.test.mjs
npm run lint
$env:BACKEND_URL = 'http://127.0.0.1:8000'
npm run build
npm run dev
```

### Bước 4. Xác minh toàn bộ hệ thống

1. Mở [http://127.0.0.1:3000](http://127.0.0.1:3000) trên trình duyệt.
2. Kiểm tra mục **FastAPI** và **PostgreSQL** cùng hiển thị **Hoạt động**.
3. Bấm **Kiểm tra lại** để xác nhận giờ kiểm tra cập nhật mà không lỗi.

<a id="daily-run"></a>

## Chạy lại hằng ngày và các lớp kiểm thử

Sau lần setup đầu, không cần tạo lại `.venv` hoặc cài dependency mỗi lần. Chạy lại `pip install -r requirements.txt` / `npm ci` khi dependency tương ứng thay đổi. Mỗi terminal mới cần thiết lập lại biến môi trường cần dùng.

**Terminal 1 — từ gốc repo, chạy DB và backend:**

```powershell
$env:POSTGRES_PASSWORD = Read-Host 'Mật khẩu PostgreSQL đã dùng khi khởi tạo' -MaskInput
# Nếu trước đây dùng cổng khác, đặt lại POSTGRES_PORT trước lệnh tiếp theo.
docker compose up -d --wait
Set-Location backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Terminal 2 — từ gốc repo, chạy frontend:**

```powershell
Set-Location frontend
$env:BACKEND_URL = 'http://127.0.0.1:8000'
npm run dev
```

Muốn kiểm tra bản production cục bộ, dừng `npm run dev` bằng `Ctrl+C`, rồi chạy `npm run build` và `npm run start` trong `frontend/`. Không chạy cả hai trên cùng cổng.

| Kiểm tra | Thư mục chạy | Lệnh | Điều kiện |
|---|---|---|---|
| Kiểm tra cấu trúc B.1 | Gốc repo | `python scripts/check_structure.py` | Cần Git và Python, không cần Docker |
| Unit + API backend | `backend/` | `.\.venv\Scripts\python.exe -m pytest tests/unit tests/api -q` | Đã cài dependency; không cần DB thật |
| Toàn bộ backend | `backend/` | `.\.venv\Scripts\python.exe -m pytest -q` | DB dev chạy, cùng biến môi trường như backend; test tích hợp cần quyền tạo schema |
| Client Health bằng giả lập | `frontend/` | `node --test src/lib/api.test.mjs` | Đã cài dependency |
| Lint frontend | `frontend/` | `npm run lint` | Đã cài dependency |
| Build frontend | `frontend/` | `npm run build` | Đã cài dependency |
| E2E trình duyệt thật | `frontend/` | `npm run test:e2e` | Setup E2E bên dưới; luôn build lại sau khi đổi frontend |

E2E không thay thế toàn bộ test backend: bộ E2E hiện kiểm tra 404 nhưng không bao phủ mọi ca 422/500; migration downgrade vẫn do test tích hợp xác minh. Duyệt nguồn D1 và thời gian dựng clone sạch là các kiểm chứng riêng.

Chạy B.1 trước khi commit. Script kiểm tra hậu tố `_old`, `_copy`, `_final` và import tĩnh bị cấm trong `backend/app/algorithms/` trên bản làm việc, kể cả file mới chưa bị Git bỏ qua. Với `.env` và `.env.*` (trừ `.env.example`), script chỉ kiểm tra tên trong Git index. Mã thoát `0` là đạt, `1` là có vi phạm, `2` là lỗi khi chạy công cụ. Để chạy test riêng, dùng `.\.venv\Scripts\python.exe -m pytest tests/unit/test_check_structure.py -q` trong `backend/`.

<a id="setup-e2e"></a>

## Setup và chạy E2E Phase 1 bằng Playwright

Nguồn cấu hình: [playwright.config.ts](frontend/playwright.config.ts), [phase1-health.spec.ts](frontend/e2e/phase1-health.spec.ts) và [package.json](frontend/package.json).

### Lần đầu trên clone sạch

Bật Docker Desktop, chờ engine Linux hoạt động. Từ gốc repo, chạy:

```powershell
docker version
docker compose version
Set-Location backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
Set-Location ../frontend
npm ci
npx playwright install chromium
npm run build
npm run test:e2e
```

Nếu đã setup dev, bỏ bước tạo/cài backend và `npm ci` khi dependency không đổi; vẫn cài Chromium ở lần đầu dùng Playwright hoặc sau khi nâng phiên bản cần browser mới. Không cần tự chạy `uvicorn`, `next start`, migration hay `docker compose up` cho E2E: test tự làm các bước này.

**Luôn chạy `npm run build` trước khi nghiệm thu E2E sau thay đổi frontend.** Harness chỉ tự build khi thiếu `.next/BUILD_ID`; nếu file đã tồn tại, nó dùng bản build hiện có và có thể kiểm thử nhầm code cũ. Dừng dev server trong cùng checkout trước khi build/E2E để tránh cùng ghi/đọc `.next`.

### Những lần chạy tiếp theo

Từ `frontend/`, chọn lệnh phù hợp; chạy lại cả file để giữ đúng thứ tự kịch bản:

```powershell
npm run build
npm run test:e2e
```

Các lựa chọn khác cũng chạy từ `frontend/`:

```powershell
# Chỉ liệt kê test; không dựng stack, không chứng minh test đạt.
npm run test:e2e -- --list

# Mở cửa sổ Chromium, làm chậm thao tác 500 ms để dễ quan sát.
npm run test:e2e:headed

# Chạy đủ bộ với Playwright Inspector để gỡ lỗi.
npm run test:e2e -- --debug

# Chạy và tạo thêm báo cáo HTML (mặc định repo chỉ báo kết quả ở terminal).
npm run test:e2e -- --reporter=list,html
npx playwright show-report
```

### Môi trường test và phạm vi 5 ca

| Thành phần | Dev mặc định | E2E mặc định |
|---|---|---|
| Project Compose | `a9e` | `a9e-e2e` |
| PostgreSQL | `127.0.0.1:5432` | `127.0.0.1:55432` |
| FastAPI | `127.0.0.1:8000` | `127.0.0.1:18000` |
| Next.js | `127.0.0.1:3000` | `127.0.0.1:13000` |
| DB / user | `endfield` | `endfield_e2e` |
| Volume | `a9e_pgdata` | `a9e-e2e_pgdata` |

Test tạo mật khẩu DB E2E ngẫu nhiên trong bộ nhớ, truyền qua môi trường của tiến trình con. Không cần cung cấp hoặc ghi mật khẩu này ra file. Harness khởi động Compose riêng, chạy `alembic upgrade head`, khởi động FastAPI và Next.js production, rồi chạy Chromium.

1. Health trả 200, `/docs` mở được và 404 trả JSON chuẩn.
2. Trang chủ báo hai dịch vụ hoạt động; nút **Kiểm tra lại** không reload cứng trang.
3. Dừng DB: Health trả 503, UI báo DB mất kết nối nhưng FastAPI còn hoạt động.
4. Bật lại DB: revision Alembic còn trong volume sau `stop/start`; Health và UI phục hồi mà không restart backend. Ca này không thay thế kiểm chứng tạo lại container bằng `down/up`.
5. Dừng FastAPI: trang vẫn hoạt động, báo FastAPI mất kết nối và DB **Chưa xác định**.

Bộ test hiện dùng `describe.serial`, một worker, không retry và dùng chung trang/trạng thái dịch vụ giữa các ca. **Không chạy đồng thời hai phiên E2E**, kể cả đổi cổng: tên project Compose vẫn cố định và mỗi lần chạy có bước xóa stack test cũ. Không dùng lọc `--grep`, `--last-failed` hoặc shard để nghiệm thu từng ca riêng; các ca sau phụ thuộc trạng thái của ca trước. Một ca lỗi có thể khiến các ca sau bị skip; không tính skip là đạt.

Nếu cổng E2E bị chiếm, đặt các cổng còn trống trong terminal chạy test:

```powershell
$env:E2E_POSTGRES_PORT = '55433'
$env:E2E_BACKEND_PORT = '18001'
$env:E2E_FRONTEND_PORT = '13001'
npm run test:e2e
# Sau khi chạy xong, bỏ ghi đè để lần sau dùng mặc định.
Remove-Item Env:E2E_POSTGRES_PORT, Env:E2E_BACKEND_PORT, Env:E2E_FRONTEND_PORT -ErrorAction SilentlyContinue
```

<a id="e2e-results"></a>

### Đọc kết quả, trace và dọn môi trường E2E

Nghiệm thu bộ hiện tại khi terminal báo **5 passed**, không fail/skip, và dịch vụ test đã được dọn. Đây là kết quả mong đợi, không phải kết quả của mọi lần chạy. Ghi commit đã chạy, lệnh và kết quả thực tế; `--list` chỉ xác nhận tìm thấy test.

Cấu hình hiện lưu trace khi lỗi trong `frontend/test-results/`, không tự cấu hình chụp screenshot hoặc video. Từ `frontend/`, tìm trace rồi mở đúng file cần xem:

```powershell
Get-ChildItem -LiteralPath test-results -Recurse -Filter trace.zip
npx playwright show-trace
```

Trong Trace Viewer, chọn file `trace.zip` vừa tìm được. Nếu lỗi xảy ra ở setup trước khi tạo trang, có thể không có trace trình duyệt. Báo cáo HTML chỉ có sau khi chạy với reporter HTML; `playwright-report/` và `test-results/` đã được bỏ qua trong Git. Kiểm tra nội dung trước khi chia sẻ trace/báo cáo.

`afterAll` cố gắng dừng tiến trình con và xóa container/network/volume `a9e-e2e`. Code hiện bỏ qua lỗi dọn Compose nên **test xanh chưa bảo đảm dọn sạch**. Sau khi chạy, kiểm tra từ gốc repo:

```powershell
docker ps -a --filter label=com.docker.compose.project=a9e-e2e
docker volume ls --filter label=com.docker.compose.project=a9e-e2e
docker network ls --filter label=com.docker.compose.project=a9e-e2e
```

Mong đợi không có tài nguyên của project test. Nếu test bị ngắt hoặc còn tài nguyên, đảm bảo không có phiên E2E nào đang chạy rồi dọn **đúng project test**, từ gốc repo:

```powershell
docker compose -p a9e-e2e -f docker-compose.yml down -v
```

Lệnh này xóa dữ liệu E2E; không bỏ `-p a9e-e2e`, vì `docker compose down -v` mặc định sẽ tác động stack dev. Lệnh Compose không dừng được Node/Uvicorn chạy trên host. Nếu còn tiến trình sau khi ngắt test, xác định PID và command line của tiến trình đang giữ cổng E2E trước khi dừng; không dừng hàng loạt mọi tiến trình Node/Python.

### Lỗi thường gặp

| Biểu hiện | Cách kiểm tra / xử lý |
|---|---|
| Không kết nối được Docker engine | Bật Docker Desktop, chọn Linux containers, chạy `docker version` và xác nhận có phần Server |
| Không tìm thấy Python venv | Tạo đúng `backend/.venv`, cài `backend/requirements.txt`; E2E không dùng Python global thay thế |
| Không tìm thấy Chromium executable | Chạy `npx playwright install chromium` tại `frontend/` sau `npm ci` |
| Không có production build hoặc UI vẫn là bản cũ | Dừng dev server cùng checkout, chạy `npm run build` rồi chạy lại toàn bộ E2E |
| Cổng bị chiếm | Dừng đúng phiên test cũ hoặc dùng các biến `E2E_*_PORT` ở trên; không đổi cổng dev để giải quyết E2E |
| Timeout chờ FastAPI/Next.js | Kiểm tra dependency, cổng và build; chạy `npm run test:e2e:headed` để quan sát hoặc `npm run test:e2e -- --debug` để gỡ lỗi. Harness hiện không lưu stdout/stderr của hai server, không mặc định coi timeout là lỗi UI |
| Ca sau bị skip | Đọc lỗi đầu tiên và sửa nguyên nhân, sau đó chạy lại cả bộ serial |
| Revision Alembic không khớp | Ca E2E số 4 so sánh `alembic_version` sau khi bật lại DB với `head` đọc từ file migration trước khi nâng cấp. Chạy `.\.venv\Scripts\python.exe -m alembic heads` trong `backend/` để kiểm tra có đúng một head, rồi kiểm tra log nâng cấp và volume của `a9e-e2e`. |
| `Read-Host` không nhận `-MaskInput` khi setup dev | Mở PowerShell 7.1+ bằng `pwsh`; phần E2E không cần nhập mật khẩu dev |

## Migration với Alembic

Chạy từ `backend` trong cùng phiên PowerShell đã cấu hình PostgreSQL. Revision gốc `3d165599b720` chỉ đánh dấu phiên bản trong `alembic_version`. FastAPI không tự chạy migration khi khởi động.

```powershell
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic history
.\.venv\Scripts\python.exe -m alembic check
```

Khi thêm bảng, cho model kế thừa `Base` từ `app.core.database` và nhập module model trong `alembic/env.py` để nạp metadata. Dùng `alembic revision --autogenerate -m "mo_ta_thay_doi"` trong môi trường ảo, kiểm tra cả hai chiều trước khi áp dụng. Không sửa revision đã áp dụng.

Test `tests/integration/test_migrations.py` cần quyền tạo schema. Test chạy nâng, hạ rồi nâng lại trong schema riêng và hoàn tác giao dịch khi đóng kết nối. Chỉ chạy `alembic downgrade base` thủ công trên DB thử nghiệm trống vì các revision sau có thể xóa dữ liệu.

## Dừng và chạy lại

Dừng frontend/backend đang chạy bằng `Ctrl+C` trong từng terminal. Các lệnh sau dành cho **stack dev**, chạy tại gốc repo (nếu đang ở `backend/` hoặc `frontend/`, chạy `Set-Location ..` trước). Dọn E2E dùng project riêng như phần trên.

```powershell
docker compose down
Remove-Item Env:POSTGRES_PASSWORD -ErrorAction SilentlyContinue
```

Volume `pgdata` giữ dữ liệu sau khi dừng. Khi chạy lại `docker compose up -d --wait` cùng mật khẩu cũ, dữ liệu đã ghi trong `pgdata` vẫn còn nguyên. Thay đổi biến khởi tạo không đổi thông tin đăng nhập trong database đã có.

### Xóa volume thử nghiệm khi cần dựng lại DB trống

Chỉ chạy lệnh sau trên môi trường thử nghiệm khi muốn xóa sạch toàn bộ dữ liệu trong volume `pgdata` và khởi tạo lại từ đầu:

```powershell
docker compose down -v
docker volume ls --filter name=a9e
```

Lệnh `-v` xóa cả named volume `pgdata`; tránh dùng lệnh này nếu cần giữ dữ liệu hiện có.

<a id="tai-lieu"></a>

## Tài liệu dự án

| Cần tìm | Tài liệu |
|---|---|
| Phạm vi và thiết kế | [Đặc tả v3](docs/chung/endfield_ai_team_builder_v3.md) · [Cấu trúc và chiều phụ thuộc](docs/chung/quy_tac_cau_truc_thu_muc.md) |
| Công việc và kết quả | [Backlog và nghiệm thu](docs/tien_do/backlog_chuc_nang.md#cong-viec) · [Kiến thức thực tế](docs/tien_do/learn.md) · [Nhật ký thay đổi](docs/tien_do/update.md) |
| API và dữ liệu | [Health API và lỗi](docs/health.md) · [Xác minh nguồn](docs/data-source.md) · [Quy định nhập dữ liệu](data/imports/README.md) |
| Cách làm việc | [Quyền sửa của AI](AGENTS.md#tai-lieu) · [Mẫu giao việc và báo cáo](docs/chung/mau-yeu-cau-va-bao-cao.md) · [Quy chuẩn học tập và nhật ký](docs/chung/quy_tac.md) · [Skill frontend](docs/chung/listskill.md) |
