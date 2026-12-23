# Kiến thức cốt lõi cần nắm chắc

Tài liệu này đi thẳng vào **kiến thức kỹ thuật chi tiết** đang được dùng trong mã nguồn dự án — giải thích bản chất, cơ chế hoạt động bên dưới, cách áp dụng trong repo và lỗi thường gặp cần tránh.

---

## 1. Docker Compose, PostgreSQL và quản lý biến môi trường

### 1.1. Phân biệt Image, Container và Named Volume
- **Image (`postgres:17-alpine`):** Khuôn mẫu chỉ đọc chứa sẵn hệ điều hành tối giản (Alpine) và bộ cài PostgreSQL 17.
- **Container (`db`):** Tiến trình đang chạy tạo ra từ image. Bản thân container là **tạm thời** — nếu xóa container, mọi dữ liệu ghi bên trong lớp container sẽ mất.
- **Named Volume (`pgdata:/var/lib/postgresql/data`):** Vùng lưu trữ nằm ngoài vòng đời container do Docker quản lý. Nhờ gắn volume vào thư mục dữ liệu của PostgreSQL:
  - `docker compose stop` / `docker compose down`: xóa/dừng container nhưng **dữ liệu bảng vẫn còn nguyên** trong `pgdata`.
  - `docker compose down -v`: xóa cả volume `pgdata` → **mất toàn bộ dữ liệu DB** (chỉ dùng khi muốn dựng DB trống lại từ đầu).

### 1.2. Port mapping `127.0.0.1:5432:5432` khác gì `5432:5432`?
Trong [docker-compose.yml](../../docker-compose.yml):
```yaml
ports:
  - "127.0.0.1:${POSTGRES_PORT:-5432}:5432"
```
- Nếu viết `"5432:5432"`, Docker mặc định mở cổng trên `0.0.0.0` (mọi card mạng) → máy khác cùng mạng Wi-Fi/LAN có thể quét thấy cổng PostgreSQL.
- Viết `"127.0.0.1:5432:5432"` khóa chặt cổng vào giao diện loopback cục bộ → chỉ tiến trình chạy trên chính máy bạn mới kết nối được.

### 1.3. Ba cú pháp biến môi trường trong `docker-compose.yml`
1. `${POSTGRES_DB:-endfield}`: Lấy từ môi trường host; nếu chưa đặt hoặc rỗng thì dùng giá trị mặc định `endfield`.
2. `- POSTGRES_PASSWORD` (không có `=` và không có default): Ép lấy từ shell hoặc `.env` cục bộ, không bao giờ hardcode mật khẩu vào file cấu hình được commit lên Git.
3. `$$POSTGRES_USER` trong `healthcheck`: Hai dấu `$$` thoát ký tự `$` để Docker Compose **không** thay thế biến ở máy host, mà truyền nguyên `$POSTGRES_USER` vào shell bên trong container tự đọc lúc chạy `pg_isready`.

### 1.4. `healthcheck` với `pg_isready`
Container ở trạng thái `Up` chỉ có nghĩa tiến trình vừa khởi chạy, **không** có nghĩa PostgreSQL đã sẵn sàng nhận truy vấn (lần đầu khởi tạo volume có thể mất vài giây). `pg_isready -h 127.0.0.1 -U ... -d ...` kiểm tra thực tế PostgreSQL đã mở cổng và chấp nhận kết nối chưa, với `interval: 5s`, `timeout: 3s`, `retries: 12`, `start_period: 10s`.

### 1.5. Tách bí mật bằng `.env`, `.env.example` và `.gitignore`
- [.env.example](../../.env.example) chỉ liệt kê **tên biến và giá trị mẫu không nhạy cảm** (`POSTGRES_PASSWORD=` để trống) để người khác biết cần cấu hình gì.
- `.gitignore` chặn `.env` để tránh lộ bí mật lên Git. Luôn có thể kiểm chứng quy tắc bỏ qua mà không cần tạo file thật bằng: `git check-ignore -v --no-index .env`.

---

## 2. FastAPI, ASGI và kiến trúc phân tầng Backend

### 2.1. ASGI và `uvicorn`
- **ASGI (Asynchronous Server Gateway Interface):** Chuẩn giao tiếp giữa web server (`uvicorn`) và ứng dụng Python (`FastAPI`), hỗ trợ xử lý bất đồng bộ nhiều kết nối đồng thời.
- `uvicorn` nhận kết nối TCP/HTTP, phân tích request rồi chuyển cho đối tượng `app = FastAPI(...)` trong [backend/app/main.py](../../backend/app/main.py).
- FastAPI tự đọc type hints + Pydantic schema để sinh tài liệu tương tác tại `/docs` (Swagger UI) và đặc tả JSON tại `/openapi.json`.

### 2.2. Kiến trúc 4 tầng bắt buộc trong dự án
Luồng gọi chỉ đi **một chiều**: `api -> services -> repositories -> models` và `api -> schemas`. Ví dụ thực tế ở endpoint `GET /api/v1/health`:

| Tầng | File thật | Trách nhiệm duy nhất | Điều bị cấm |
|---|---|---|---|
| **API / Router** | [api/v1/health.py](../../backend/app/api/v1/health.py) | Nhận request, lấy `session` qua `Depends`, gọi service, chọn HTTP status (`200`/`503`) và header (`Cache-Control: no-store`) | Không viết SQL, không tính điểm, không chứa logic nghiệp vụ |
| **Schema** | [schemas/health.py](../../backend/app/schemas/health.py) | Khóa cấu trúc JSON đầu vào/đầu ra bằng Pydantic `BaseModel` | Không định nghĩa bảng DB |
| **Service** | [services/health.py](../../backend/app/services/health.py) | Điều phối nghiệp vụ, chuyển lỗi kỹ thuật (`SQLAlchemyError`) thành kết quả nghiệp vụ (`bool`) | Không trả `JSONResponse`, không gắn mã HTTP |
| **Repository** | [repositories/health.py](../../backend/app/repositories/health.py) | Chạy truy vấn SQL (`session.scalar(select(1)) == 1`) | Không chứa logic nghiệp vụ, không gọi HTTP ngoài |

**Lợi ích cốt lõi:** Khi cần đổi cách kiểm tra DB hoặc thêm logic tính điểm ở Phase 4, bạn chỉ sửa đúng tầng đó mà không phá vỡ hợp đồng HTTP hay làm phình route.

### 2.3. `def` vs `async def` trong FastAPI (rất hay mắc lỗi)
- Khi route khai báo `async def`, FastAPI chạy hàm **trực tiếp trên event loop chính**. Nếu bên trong gọi thao tác đồng bộ tốn thời gian (như SQLAlchemy `Session` đồng bộ đang chờ PostgreSQL), **toàn bộ event loop bị treo**, mọi request khác phải đợi.
- Khi route khai báo `def` thường (như `def health(...)` ở [api/v1/health.py](../../backend/app/api/v1/health.py)), FastAPI tự chạy hàm đó trong **threadpool riêng** nên không làm tắc event loop.
- Ngược lại, trong hàm `async def` bắt buộc (như `database_lifespan`), mọi lời gọi đồng bộ chặn I/O như `engine.dispose()` phải bọc qua `await run_in_threadpool(engine.dispose)` ([database.py](../../backend/app/core/database.py)).

### 2.4. Dependency Injection với `Depends` và `yield`
```python
def get_session(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as session:
        yield session
```
- Khi route khai báo `session: Session = Depends(get_session)`, FastAPI tự chạy phần **trước `yield`** để mở một `Session` mới cho request đó, truyền vào hàm route.
- Sau khi route trả kết quả (hoặc ngay cả khi route ném exception), FastAPI chạy tiếp phần **sau `yield`** → thoát khối `with` → tự động đóng `Session` và trả kết nối về pool, tránh rò rỉ kết nối.

### 2.5. Hợp đồng HTTP, Pydantic `Literal` và ẩn lỗi nhạy cảm
- Trong [schemas/health.py](../../backend/app/schemas/health.py), `Literal["ok"]`, `Literal["DATABASE_UNAVAILABLE"]` khóa cứng giá trị hợp lệ của JSON cả lúc chạy lẫn trên OpenAPI (`responses={503: {"model": DatabaseUnavailable}}`).
- **Tại sao trả `503` chứ không trả `500` khi DB chết?** `503 Service Unavailable` mang nghĩa chính xác "dịch vụ phụ thuộc tạm thời không sẵn sàng, có thể thử lại"; còn `500` nghĩa là lỗi code không lường trước bên trong backend.
- **Header `Cache-Control: no-store`:** Cấm mọi tầng trung gian (proxy, CDN, trình duyệt) lưu đệm kết quả health, vì trạng thái hệ thống phải luôn là thời gian thực.
- **Không lộ chi tiết nội bộ:** `database_ready()` bắt `SQLAlchemyError` và chỉ trả `False`; thông điệp lỗi gốc của `psycopg` (có thể chứa host, user, chi tiết socket) tuyệt đối không bị đưa ra response JSON.

---

## 3. SQLAlchemy 2.0 và quản lý kết nối PostgreSQL (`psycopg` v3)

### 3.1. Phân biệt `Engine`, `sessionmaker` và `Session`
Đây là 3 khái niệm nền tảng nhất khi làm việc với ORM:

1. **`Engine` (`create_engine(...)`):**
   - Tạo **1 lần duy nhất** khi ứng dụng khởi động.
   - Chứa cấu hình driver (`postgresql+psycopg` — tức driver `psycopg` thế hệ 3) và **Connection Pool** (kho giữ sẵn các kết nối TCP tới PostgreSQL để tái sử dụng, tránh tốn thời gian bắt tay TCP + xác thực ở mỗi request).
2. **`sessionmaker(bind=engine)`:**
   - Nhà máy sinh `Session` gắn với `engine` trên.
   - Được lưu trong `app.state.session_factory` ở [database.py](../../backend/app/core/database.py) thay vì biến toàn cục để mỗi instance `FastAPI` (kể cả trong test) có vòng đời sạch và cô lập.
3. **`Session`:**
   - Tạo **1 cái riêng cho mỗi HTTP request** (không bao giờ chia sẻ một `Session` giữa nhiều request cùng lúc).
   - Quản lý Identity Map và ranh giới **transaction** (`commit`, `rollback`).
   - Trong dự án này, `get_session` **không tự `commit()`** — caller (service/repository) quyết định khi nào `commit` để kiểm soát chính xác một nghiệp vụ nhiều bước thành công cùng nhau hoặc rollback cùng nhau.

### 3.2. Dựng chuỗi kết nối an toàn bằng `URL.create(...)`
Trong [database.py](../../backend/app/core/database.py):
```python
URL.create(
    "postgresql+psycopg",
    username=os.getenv("POSTGRES_USER") or "endfield",
    password=os.getenv("POSTGRES_PASSWORD"),
    host="127.0.0.1",
    port=int(os.getenv("POSTGRES_PORT") or "5432"),
    database=os.getenv("POSTGRES_DB") or "endfield",
)
```
**Vì sao không nối chuỗi `f"postgresql+psycopg://{user}:{password}@..."`?** Nếu mật khẩu chứa ký tự đặc biệt như `@`, `:`, `#`, `%` hoặc `/`, nối chuỗi sẽ làm hỏng cú pháp URL. `URL.create()` tự mã hóa an toàn mọi thành phần.

### 3.3. Bốn cơ chế sống còn của `create_engine` và `database_lifespan`
1. **Kết nối lười (Lazy connection):** `create_engine()` và `sessionmaker()` chỉ tạo đối tượng trong RAM, **chưa mở kết nối TCP tới PostgreSQL** lúc khởi động. Nhờ vậy FastAPI vẫn bật được khi PostgreSQL chưa chạy.
2. **`pool_pre_ping=True`:** Trước khi lấy một kết nối cũ từ pool ra dùng, SQLAlchemy gửi một kiểm tra nhỏ xem kết nối còn sống không. Nếu PostgreSQL vừa tắt rồi bật lại, pool tự hủy kết nối chết và mở kết nối mới → **backend tự phục hồi không cần restart**.
3. **`hide_parameters=True`:** Nếu câu SQL lỗi, SQLAlchemy không in giá trị tham số vào log/exception, tránh lộ dữ liệu nhạy cảm.
4. **`connect_args={"connect_timeout": 5}`:** Giới hạn tối đa 5 giây chờ thiết lập kết nối PostgreSQL, tránh treo thread vô thời hạn khi DB không phản hồi.

### 3.4. Vòng đời `lifespan` (`@asynccontextmanager`)
```python
@asynccontextmanager
async def database_lifespan(app: FastAPI) -> AsyncIterator[None]:
    engine = create_engine(...)
    app.state.session_factory = sessionmaker(bind=engine)
    try:
        yield
    finally:
        del app.state.session_factory
        await run_in_threadpool(engine.dispose)
```
- Trước `yield`: chạy 1 lần lúc khởi động server.
- Trong `finally` (sau `yield`): luôn chạy lúc tắt server để xóa `session_factory` và đóng toàn bộ kết nối trong pool (`engine.dispose()`), kể cả khi ứng dụng dừng bất thường.

### 3.5. Cú pháp SQLAlchemy 2.0
- Dùng `class Base(DeclarativeBase):` làm lớp cha chung cho mọi ORM model; toàn bộ định nghĩa bảng sẽ đăng ký vào `Base.metadata`.
- Truy vấn kiểu 2.0 dùng `select(...)` + `session.scalar(...)` (trả về 1 giá trị vô hướng đầu tiên, ví dụ `session.scalar(select(1)) == 1`), không dùng API cũ `session.query(...)` của SQLAlchemy 1.x.

---

## 4. Alembic và quản lý Migration Database

### 4.1. Bản chất của Migration
Migration giống như **Git cho cấu trúc database**: mỗi thay đổi bảng/cột/index/ràng buộc là một file Python (revision) có:
- `revision`: mã định danh hiện tại (ví dụ `3d165599b720`).
- `down_revision`: mã của revision ngay trước nó (tạo thành chuỗi lịch sử; revision gốc có `down_revision = None`).
- `upgrade()`: câu lệnh áp dụng thay đổi mới.
- `downgrade()`: câu lệnh hoàn tác thay đổi đó.
- Alembic lưu mã revision hiện đang áp dụng vào bảng `alembic_version` trong PostgreSQL.

### 4.2. Cách `alembic.ini` và `alembic/env.py` kết nối với ứng dụng
- Trong [backend/alembic.ini](../../backend/alembic.ini): **không ghi `sqlalchemy.url`**, chỉ khai báo `script_location = %(here)s/alembic` và `prepend_sys_path = %(here)s` để Python tìm thấy gói `app/`.
- Trong [backend/alembic/env.py](../../backend/alembic/env.py):
  - Import trực tiếp `Base, database_url` từ `app.core.database` → dùng chung một nguồn biến môi trường duy nhất với FastAPI.
  - `target_metadata = Base.metadata`: khi chạy `alembic revision --autogenerate`, Alembic so sánh `Base.metadata` (code Python) với schema thật (PostgreSQL) để sinh lệnh khác biệt.
  - **Lỗi hay gặp nhất khi sang Phase 2:** Tạo file model mới trong `backend/app/models/` nhưng **quên import module đó vào `alembic/env.py`** → Python chưa nạp class model → `Base.metadata` không biết bảng đó tồn tại → autogenerate sinh file rỗng!
  - **`poolclass=NullPool`:** Lệnh CLI migration chạy một lần rồi thoát nên tắt pool để đóng kết nối ngay khi xong.
  - **Chế độ Online vs Offline:** Online kết nối trực tiếp DB để chạy SQL; Offline (`literal_binds=True`) chỉ xuất ra SQL văn bản mà không cần kết nối DB.
  - **`context.config.attributes.get("connection")`:** Cửa mở cho phép code test truyền sẵn một `connection` đang nằm trong transaction vào Alembic thay vì để Alembic tự mở kết nối mới.

### 4.3. Kỹ thuật kiểm thử migration cô lập trên PostgreSQL
Trong [backend/tests/integration/test_migrations.py](../../backend/tests/integration/test_migrations.py):
```python
with engine.connect() as connection:
    schema = f"test_migration_{uuid4().hex}"
    connection.exec_driver_sql(f"CREATE SCHEMA {schema}")
    connection.exec_driver_sql(f"SET LOCAL search_path TO {schema}")
    config.attributes["connection"] = connection
    ...
    command.upgrade(config, "head")
    command.downgrade(config, "base")
    command.upgrade(config, "head")
```
Hiểu 3 điểm mấu chốt của đoạn code này:
1. **Schema trong PostgreSQL** giống như thư mục tên (namespace) chứa các bảng; mặc định PostgreSQL dùng schema `public`.
2. **`SET LOCAL search_path TO <schema>`** đổi đường dẫn tìm/tạo bảng về schema tạm **chỉ trong phạm vi transaction hiện tại**.
3. Trong SQLAlchemy 2.0, `with engine.connect() as connection:` mở transaction ngầm và **tự động rollback** khi thoát khối `with` nếu không gọi `connection.commit()`. Nhờ đó PostgreSQL tạo schema tạm, chạy đủ vòng `upgrade -> downgrade -> upgrade` (kể cả DDL `CREATE TABLE`, `DROP TABLE` vì PostgreSQL hỗ trợ transactional DDL!), rồi xóa sạch không để lại dấu vết gì trong DB thật.

---

## 5. Next.js App Router, React 19 và TypeScript

### 5.1. Server Component vs Client Component (`"use client"`)
Trong Next.js App Router (`frontend/src/app/`):
- **Server Component (mặc định, không cần directive):**
  - Chạy **chỉ trên server Node.js** (như [page.tsx](../../frontend/src/app/page.tsx) và [layout.tsx](../../frontend/src/app/layout.tsx)).
  - Được viết `async function Status()`, gọi `fetch` trực tiếp sang backend, đọc biến môi trường server `process.env.BACKEND_URL` mà **không lộ ra trình duyệt** và **không cần cấu hình CORS** cho trang này.
  - Không gửi code JS của component xuống trình duyệt → tải trang nhẹ hơn.
  - **Không được** dùng `useState`, `useEffect`, `onClick`, `window`.
- **Client Component (dòng đầu có `"use client";`):**
  - Chỉ tách cho những phần nhỏ cần tương tác trình duyệt — như [RefreshButton.tsx](../../frontend/src/components/ui/RefreshButton.tsx).
  - Được dùng event handler (`onClick`) và React/Next hooks (`useRouter`, `useTransition`).

### 5.2. Dynamic Rendering (`await connection()`) và `<Suspense>`
- Next.js mặc định cố gắng render tĩnh (tạo HTML sẵn lúc build) nếu trang không đọc dữ liệu gắn với request. Với trang kiểm tra trạng thái hệ thống, kết quả tĩnh sẽ **sai ngay lập tức**.
- Gọi `await connection()` (từ `next/server`) trong `Status()` báo rõ cho Next.js: *"Chờ có request HTTP thật từ người dùng rồi mới chạy component này — luôn render động."*
- Bọc `<Status />` trong `<Suspense fallback={<p>Đang kiểm tra kết nối…</p>}>` giúp Next.js gửi khung trang (`header`, tiêu đề, nút bấm) về trình duyệt ngay lập tức, sau đó mới điền phần kết quả trạng thái khi `getHealth()` hoàn tất (streaming SSR).

### 5.3. Cơ chế nút "Kiểm tra lại": `useRouter().refresh()` + `useTransition()`
Trong [RefreshButton.tsx](../../frontend/src/components/ui/RefreshButton.tsx):
```tsx
const router = useRouter();
const [pending, startTransition] = useTransition();
// onClick={() => startTransition(() => router.refresh())}
```
- `router.refresh()` gửi yêu cầu lên Next.js server để **chạy lại các Server Component của route hiện tại** và cập nhật phần DOM thay đổi, giữ nguyên toàn bộ trạng thái client (không reload cứng như `window.location.reload()`).
- `useTransition()` bọc hành động bất đồng bộ này và cung cấp cờ `pending`:
  - Khi `pending === true`: khóa nút (`disabled={pending}`), gắn `aria-busy={pending}`, đổi chữ sang *"Đang kiểm tra…"*, xoay icon (`motion-safe:animate-spin` — tôn trọng thiết lập giảm chuyển động của hệ điều hành).
  - Ngăn người dùng bấm liên tục tạo nhiều request chồng chéo.

### 5.4. Gọi API an toàn & phòng thủ bằng TypeScript ([api.ts](../../frontend/src/lib/api.ts))
1. **Union type hẹp + `Record<Health, string>`:**
   ```ts
   export type Health = "healthy" | "database-down" | "offline" | "timeout" | "invalid";
   const messages: Record<Health, string> = { ... };
   ```
   TypeScript kiểm tra lúc biên dịch: nếu thêm 1 trạng thái mới vào `Health` mà quên viết thông điệp trong `messages`, trình biên dịch báo lỗi ngay (exhaustiveness checking).
2. **Ba tùy chọn bảo vệ cho `fetch`:**
   - `cache: "no-store"`: không bao giờ lấy kết quả cũ từ cache.
   - `redirect: "error"`: từ chối mọi HTTP 3xx redirect lạ (tránh bị chuyển hướng sang trang HTML đăng nhập/lỗi rồi tưởng là phản hồi API).
   - `signal: AbortSignal.timeout(7000)`: tự hủy request sau 7 giây để server không bị treo.
3. **Không chỉ nhìn mã HTTP — phải kiểm tra cấu trúc JSON (Defensive Parsing):**
   - Mã `503` từ một reverse proxy bị cấu hình sai có thể trả HTML hoặc `{}` chứ không phải FastAPI trả!
   - Vì vậy `getHealth()` kiểm tra đúng từng trường: `response.status === 503 && body?.code === "DATABASE_UNAVAILABLE" && body?.details?.backend === "ok" && body?.details?.database === "unavailable"` mới kết luận `"database-down"`.
   - Trong `catch (error)`:
     - `signal.aborted` hoặc `error.name === "TimeoutError"` → `"timeout"`.
     - `error instanceof SyntaxError` (lỗi từ `response.json()` khi body không phải JSON hợp lệ) → `"invalid"`.
     - Các lỗi mạng khác (`TypeError` khi từ chối kết nối) → `"offline"`.
4. **Suy luận trạng thái thành phần không đoán mò:** Khi `state` là `"offline"`, `"timeout"` hoặc `"invalid"`, trang chủ hiển thị PostgreSQL là **"Chưa xác định"** chứ không đoán là "Mất kết nối", vì chưa nhận được bằng chứng nào từ phía database.

### 5.5. Ngữ nghĩa HTML & Khả năng truy cập (Accessibility)
- Dùng `<header>`, `<main>`, `<section aria-live="polite">` (trình đọc màn hình tự thông báo nhẹ khi trạng thái cập nhật) và danh sách mô tả `<dl>` / `<dt>` / `<dd>` cho cặp *Tên dịch vụ – Trạng thái*.
- Các SVG trang trí gắn `aria-hidden="true"` để trình đọc màn hình bỏ qua.

---

## 6. Kiểm thử tự động (Backend `pytest` + `httpx` & Frontend `node:test`)

### 6.1. Tách rõ 2 loại test để chạy nhanh và biết lỗi ở tầng nào
| Loại test | Thư mục / File | Cần PostgreSQL thật? | Mục đích |
|---|---|---|---|
| **API / Unit test** | [test_main.py](../../backend/tests/api/test_main.py), [test_health.py](../../backend/tests/api/test_health.py), [api.test.mjs](../../frontend/src/lib/api.test.mjs) | Không | Kiểm tra hợp đồng OpenAPI, cấu trúc JSON, xử lý lỗi bằng mock — chạy cực nhanh ở mọi môi trường |
| **Integration test** | [test_database.py](../../backend/tests/integration/test_database.py), [test_migrations.py](../../backend/tests/integration/test_migrations.py), [test_health_recovery.py](../../backend/tests/integration/test_health_recovery.py) | Có | Kiểm tra kết nối thật với PostgreSQL, vòng đời session, migration 2 chiều và phục hồi kết nối thật |

### 6.2. Test FastAPI trong bộ nhớ với `httpx.ASGITransport`
```python
async with app.router.lifespan_context(app):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/health")
```
- **Điểm cực kỳ quan trọng cần nhớ:** `httpx.ASGITransport` gọi thẳng vào app ASGI trong RAM (không cần bật `uvicorn`), nhưng **KHÔNG tự chạy `lifespan`**. Nếu quên bọc `async with app.router.lifespan_context(app):`, `app.state.session_factory` sẽ không tồn tại và test sẽ lỗi `AttributeError`.
- Trong [backend/pytest.ini](../../backend/pytest.ini): `pythonpath = .` và `testpaths = tests` giúp chạy `pytest` từ `backend/` nhận ngay `from app.main import app` mà không phải cài gói hay chỉnh `PYTHONPATH`.

### 6.3. Mocking có kiểm soát (Python & Node.js)
- **Python (`unittest.mock.patch`):**
  - `with patch("psycopg.connect", side_effect=psycopg.OperationalError("private connection details")) as connect:` thay thế tạm hàm mở kết nối của driver PostgreSQL bằng lỗi giả lập.
  - `connect.assert_not_called()` chứng minh bằng chứng cứng: lúc FastAPI khởi động (vào `lifespan`), không có cuộc gọi kết nối DB nào xảy ra.
  - Khi thoát khối `with patch(...)`, hàm `psycopg.connect` thật tự động được khôi phục → dùng ngay để kiểm chứng phục hồi từ `503` sang `200` trên cùng một app ([test_health_recovery.py](../../backend/tests/integration/test_health_recovery.py)).
- **Node.js tích hợp sẵn (`node:test` trong [api.test.mjs](../../frontend/src/lib/api.test.mjs)):**
  - `t.mock.method(globalThis, "fetch", async () => ...)`: thay tạm `fetch` chỉ trong phạm vi 1 test và tự khôi phục khi test kết thúc.
  - `t.after(...)`: đăng ký hàm dọn dẹp (khôi phục `process.env.BACKEND_URL` về giá trị cũ) đảm bảo chạy ngay cả khi assertion bên trong test thất bại, tránh test trước làm hỏng test sau.
  - `assert.equal` / `assert.ok` từ `node:assert/strict` so sánh chặt (`===`).

---

## 7. 10 câu tự kiểm tra để biết mình đã nắm chắc toàn bộ nền tảng

Tự trả lời thành lời (không nhìn code); câu nào ngập ngừng thì đọc lại đúng mục tương ứng ở trên:

1. Chạy `docker compose down` và `docker compose down -v` khác nhau thế nào với dữ liệu PostgreSQL?
2. Tại sao `docker-compose.yml` dùng `127.0.0.1:5432:5432` và `$$POSTGRES_USER` (2 dấu `$`)?
3. Vì sao route `health()` trong FastAPI viết bằng `def` thay vì `async def`, còn `engine.dispose()` trong `database_lifespan` lại phải bọc `run_in_threadpool`?
4. `Engine`, `sessionmaker` và `Session` trong SQLAlchemy 2.0 khác nhau về số lượng và vòng đời thế nào?
5. Hai cơ chế nào giúp FastAPI khởi động được khi PostgreSQL đang tắt và tự phục hồi khi PostgreSQL bật lại mà không cần restart backend?
6. Khi sang Phase 2 viết model bảng đầu tiên trong `backend/app/models/`, cần làm thêm bước gì trong `alembic/env.py` để autogenerate nhận ra bảng đó?
7. `test_migrations.py` làm thế nào để chạy `upgrade -> downgrade -> upgrade` trên PostgreSQL thật mà không làm bẩn schema `public`?
8. Vì sao `page.tsx` gọi `await connection()`, vì sao `RefreshButton.tsx` phải có `"use client"`, và vì sao tab Network trình duyệt không thấy request trực tiếp tới FastAPI?
9. Khi `GET /api/v1/health` trả HTTP `503` với body `{}` rỗng, `getHealth()` trả về `"database-down"` hay `"invalid"`? Tại sao?
10. Khi test FastAPI bằng `httpx.ASGITransport`, điều gì xảy ra nếu quên bọc `async with app.router.lifespan_context(app):`?

## 8. Hợp đồng lỗi JSON và exception handler — mục 1.6 (2026-12-21)

**Vấn đề và kiến thức cần biết trước.** Cần hiểu HTTP status, exception Python, Pydantic và dependency `Depends`. Trước thay đổi, Health 503 đã có `{code, message, details}`, nhưng 404/422 dùng định dạng `detail` mặc định của framework và exception chưa xử lý có thể trả plain text 500. Client phải hiểu nhiều định dạng cho cùng một khái niệm lỗi.

**So sánh cũ vs mới.** Nay [ErrorResponse](../../backend/app/schemas/error.py) định nghĩa ba trường chung: `code` để chương trình phân loại, `message` để hiển thị, `details` để cung cấp dữ kiện có cấu trúc hoặc `null`. [main.py](../../backend/app/main.py) đăng ký handler và khai báo schema OpenAPI cho 404/422/500. Health 200/503 vẫn giữ nguyên response và schema riêng, nên frontend cũ tiếp tục đọc được trạng thái DB. Thay đổi tương thích với client Health, nhưng client nào đọc `detail` mặc định cần chuyển sang ba trường mới.

**Bản chất và nguyên lý.** Exception handler là hàm được framework gọi khi một loại exception thoát khỏi route hoặc dependency. Trong [core/errors.py](../../backend/app/core/errors.py), `register_error_handlers()` đăng ký các loại `HTTPException`, `RequestValidationError`, `SQLAlchemyError` và `Exception`. Framework chọn handler theo loại exception; handler cụ thể cho SQLAlchemy có ưu tiên trước xử lý lỗi chung. Handler trả `JSONResponse` với HTTP status riêng, không biến mọi lỗi thành HTTP 200.

**Luồng hoạt động và khái niệm mới.** Không tìm thấy route sẽ gây `starlette.exceptions.HTTPException`; đăng ký lớp này bao phủ cả lỗi router lẫn `fastapi.HTTPException` kế thừa nó. Dữ liệu đầu vào không hợp lệ gây `RequestValidationError` trước khi route thực hiện nghiệp vụ. Handler chỉ giữ `loc` (vị trí như `["body", "count"]`) và `type` (loại như `int_parsing`), bỏ `input`, `ctx` và message tùy chỉnh để không phản chiếu giá trị người dùng hay nội dung exception. Các lỗi nội bộ/DB trả thông báo cố định, không dùng `str(exc)`.

**Pydantic và OpenAPI khác nhau thế nào?** `ErrorResponse(...).model_dump()` chuyển model đã được kiểm tra thành dict để `JSONResponse` mã hóa. `JsonValue` giới hạn details về các kiểu biểu diễn được bằng JSON. Khai báo `responses` trong FastAPI mô tả hợp đồng trên OpenAPI; nó không tự biến mọi exception thành schema đó. Vì vậy cần cả model, handler khi chạy và test response thực tế. Lỗi Health đã đúng hợp đồng nên không cần đổi sang kế thừa một lớp mới chỉ để tái cấu trúc.

**Vì sao chọn cách này; lợi ích và đánh đổi.** Handler dùng thư viện đã có, tập trung cơ chế HTTP ở hạ tầng, không đưa tính điểm hay SQL vào route. Giữ headers của HTTPException để 405 vẫn có `Allow`, 429 vẫn có `Retry-After`. Đổi lại, thông báo HTTPException tùy chỉnh bị thay bằng tên status chuẩn; validation chi tiết hơn có thể cần bảng thông báo riêng sau này. SQLAlchemyError chung trả 500 `DATABASE_ERROR`, vì không đủ dữ kiện để kết luận mọi lỗi DB đều là mất kết nối. Health đã xác định không phục vụ được truy vấn nên tiếp tục trả 503 `DATABASE_UNAVAILABLE`.

**Giới hạn và lỗi thường gặp.** Cần giữ debug tắt: middleware debug có thể trả traceback thay handler 500. Handler không thay được response đã gửi, cũng không xử lý sự cố khởi động hay lỗi proxy. Không trả nguyên `exc.errors()` vì có thể chứa dữ liệu đầu vào hoặc đối tượng không mã hóa được. Không chỉ kiểm tra status mà bỏ qua body và header. Không suy ra DB hoạt động từ việc test giả lập đạt.

**Kiểm thử và tự thực hiện.** [test_errors.py](../../backend/tests/api/test_errors.py) dùng `httpx.ASGITransport(..., raise_app_exceptions=False)` để quan sát response 500 thay vì ném lại exception vào test. Dependency override gây lỗi có kiểm soát và được khôi phục trong `finally`, tránh ảnh hưởng test sau. Route validation thử nghiệm nằm trong app riêng của test, không thêm endpoint sản phẩm. 12 ca mới và 3 test API cũ đạt; 8 test Node đạt. Toàn bộ backend có 3 test DB thất bại do môi trường, không bị xóa, sửa hay đánh dấu skip.

Bài tập: tự viết lại handler 404 và test so sánh đúng ba khóa JSON; giải thích vì sao chỉ thêm `responses` không thay đổi runtime; dự đoán HTTP 500 khi `get_session` ném `RuntimeError` khác lỗi `SQLAlchemyError` ở `code` nào; giải thích vì sao phải giữ `Allow` khi đổi body 405. Chạy `pytest tests/api -q` trong backend để tự kiểm chứng. Liên hệ [quy chuẩn học tập](../chung/quy_tac.md#p1-3-lo-trinh) — Giai đoạn 4: FastAPI và Giai đoạn 10: Docker, kiểm thử và triển khai.

## 9. Kiểm chứng độ bền volume PostgreSQL và kết nối qua Docker Compose — mục 1.3 (2026-12-21)

**Kiến thức / chủ đề kỹ thuật:** Vòng đời container vs named volume (`pgdata`), kiểm chứng giữ dữ liệu qua chu kỳ `down`/`up`, cách viết integration test kết nối PostgreSQL qua biến môi trường mà không phá trạng thái container đang chạy.

**Kiến thức cần biết trước:** Docker Compose (`up -d --wait`, `down`, `down -v`, `volume ls`), biến môi trường PowerShell (`$env:...`), SQLAlchemy `create_engine(..., poolclass=NullPool)` và transaction `engine.begin()` vs `engine.connect()`.

**So sánh cũ vs mới:**
- **Cách cũ (trước mục 1.3):** Dự án đã có `docker-compose.yml` và `.env.example`, nhưng chưa chạy kiểm chứng thực tế trên Docker engine, chưa chứng minh dữ liệu sống sót qua chu kỳ `down` → `up`, chưa có file test riêng khóa hợp đồng Compose/env và `README.md` chỉ nhắc tránh `down -v` chứ chưa có khối lệnh rõ cách xóa volume thử nghiệm. Kết quả là 3 test tích hợp DB (`test_database.py`, `test_migrations.py`, `test_health_recovery.py`) trước đó bị fail khi Docker chưa chạy.
- **Cách mới (sau mục 1.3):**
  1. [README.md](../../README.md) bổ sung mục lệnh rõ ràng để xóa volume thử nghiệm (`docker compose down -v` + `docker volume ls --filter name=a9e`).
  2. [test_postgres_compose.py](../../backend/tests/integration/test_postgres_compose.py) khóa tự động 3 khía cạnh: hợp đồng `docker-compose.yml` & `.env.example`, kết nối PostgreSQL >= 17 qua biến môi trường, và xác nhận dữ liệu `COMMIT` trong transaction đọc lại được từ kết nối hoàn toàn mới trên schema riêng tự dọn sạch.
  3. Kiểm chứng trực tiếp với Docker Desktop thật: ghi dòng đánh dấu vào `pgdata` → `docker compose down` (container mất, volume `a9e_pgdata` còn) → `docker compose up -d --wait` (đọc lại đúng dòng đánh dấu) → chạy đạt toàn bộ `21/21` test backend (gồm cả 3 test DB cũ + 3 test mới) → dọn sạch volume tạm bằng `docker compose down -v`.

**Bản chất và nguyên lý hoạt động:**
- **Vì sao `test_postgres_compose.py` KHÔNG gọi `docker compose down` bên trong `pytest`?** Nếu một test trong `pytest` tự tắt container Docker, nó sẽ làm hỏng các test chạy song song hoặc tắt DB phát triển đang mở, đồng thời không chạy được trong môi trường CI dùng PostgreSQL service container (không có Docker-in-Docker). Do đó ta tách rõ: `pytest` kiểm tra hợp đồng file cấu hình + kết nối env + độ bền commit giữa các kết nối (`with engine.begin()` tự `COMMIT` khi thoát block, khác với `with engine.connect()` tự `ROLLBACK`); còn kiểm chứng vòng đời `down`/`up`/`down -v` chạy ở tầng vận hành Docker Compose.
- **Vì sao sau khi chạy kiểm chứng tự động nên dọn bằng `docker compose down -v`?** Image `postgres:17-alpine` chỉ áp dụng `POSTGRES_PASSWORD` ở **lần khởi tạo volume đầu tiên** (khi thư mục `/var/lib/postgresql/data` trống). Nếu để lại volume `a9e_pgdata` tạo bằng mật khẩu tạm, lần sau người dùng bật Docker với mật khẩu riêng sẽ bị PostgreSQL từ chối xác thực.

**File và đoạn code liên quan:**
- [docker-compose.yml](../../docker-compose.yml) và [.env.example](../../.env.example)
- [README.md](../../README.md) — mục `Dừng và chạy lại` và `Xóa volume thử nghiệm khi cần dựng lại DB trống`
- [backend/tests/integration/test_postgres_compose.py](../../backend/tests/integration/test_postgres_compose.py) — 3 ca test hợp đồng Compose, kết nối env và độ bền dữ liệu giữa các kết nối

**Lợi ích thực tế và đánh đổi / giới hạn:**
- **Lợi ích:** Toàn bộ lưới an toàn backend (`21/21` test) đã xanh thật trên PostgreSQL 17; bảo vệ chống vô tình sửa hỏng cấu hình bảo mật (lộ cổng `0.0.0.0` hoặc hardcode `POSTGRES_PASSWORD`).
- **Đánh đổi / giới hạn:** Các test trong `tests/integration/` vẫn yêu cầu Docker Desktop đang chạy và có biến `POSTGRES_PASSWORD` khớp volume hiện hành; kiểm chứng cài đặt trên máy sạch từ đầu thuộc phạm vi mục `1.10`.

**Lỗi thường gặp cần tránh:**
- Đổi `$env:POSTGRES_PASSWORD` nhưng quên rằng volume `a9e_pgdata` cũ vẫn giữ mật khẩu của lần khởi tạo đầu tiên → gặp lỗi `password authentication failed` (cần dùng đúng mật khẩu cũ, hoặc trên DB thử nghiệm thì chạy `docker compose down -v`).
- Dùng `engine.connect()` mà không `commit()` rồi kỳ vọng kết nối khác đọc được dữ liệu (phải dùng `engine.begin()` hoặc `connection.commit()`).
- Truyền chuỗi SQL có nhiều dấu nháy đơn lồng trong `sh -c '...'` trên Windows PowerShell dễ lỗi tách tham số; nên pipe SQL qua stdin vào `docker compose exec -T db psql -v ON_ERROR_STOP=1 ...`.

**Tự kiểm tra:**
1. Phân biệt `with engine.connect() as conn:` với `with engine.begin() as conn:` trong SQLAlchemy 2.0.
2. Giải thích vì sao `test_compose_and_env_example_contract` phải kiểm tra cả `POSTGRES_PASSWORD=` không xuất hiện trong `docker-compose.yml` lẫn `POSTGRES_PASSWORD` rỗng trong `.env.example`.
3. Tự chạy vòng `docker compose up -d --wait` → tạo 1 bảng tạm → `docker compose down` → `docker compose up -d --wait` → `SELECT` lại → `pytest -v tests/integration/test_postgres_compose.py` để xác nhận trực tiếp. Liên hệ [quy chuẩn học tập](../chung/quy_tac.md#p1-3-lo-trinh) — Giai đoạn 5, Giai đoạn 6 và Giai đoạn 10.

## 10. Quản lý `.gitignore`, trạng thái `tracked` vs `untracked` và kiểm thử khung repo — mục 1.1 (2026-12-21)

**Kiến thức / chủ đề kỹ thuật:** Cơ chế `.gitignore` của Git (phân biệt file đã `tracked` và file `untracked`), kiểm tra quy tắc bỏ qua không cần tạo file thật bằng `git check-ignore --no-index`, và viết unit test tự động khóa cấu trúc repo + chống lộ file bí mật.

**Kiến thức cần biết trước:** Git index (staging area), lệnh `git status`, `git ls-files`, `git check-ignore`, quy ước `.env` vs `.env.example`.

**So sánh cũ vs mới:**
- **Cách cũ (trước mục 1.1 hoàn tất):** Khung thư mục và `.gitignore` đã có từ commit đầu, nhưng cây làm việc còn nhiều thay đổi dở dang (`.gitignore`, `AGENTS.md`, `.agents/` untracked, xóa 2 file ở gốc) nên `git status` không sạch và chưa có unit test tự động xác nhận `.env` luôn bị bỏ qua cũng như không có file khóa bí mật nào lọt vào Git.
- **Cách mới (sau mục 1.1):**
  1. [.gitignore](../../.gitignore) bổ sung quy tắc bỏ qua `.agents/` (8 skill FE dùng cục bộ) cùng `docs/` (mặc định bỏ qua file mới chưa theo dõi), giữ nguyên quy tắc chặn `.env`, `.env.*` (ngoại trừ `!.env.example`) và file khóa `*.pem`, `*.key`, `*.p12`, `*.pfx`.
  2. [backend/tests/unit/test_repo_setup.py](../../backend/tests/unit/test_repo_setup.py) kiểm chứng tự động 3 việc: tồn tại đủ file/thư mục khung ở gốc, `git check-ignore --no-index .env` khớp quy tắc mà không tạo `.env`, và `git ls-files` không chứa bất kỳ file bí mật cấm nào.
  3. Toàn bộ thay đổi được commit gọn lên `develop` giúp `git status --short` trống hoàn toàn.

**Bản chất và nguyên lý hoạt động:**
- **Vì sao Git vẫn thấy thay đổi trong `docs/`?** Quy tắc bỏ qua chỉ tác động đến file chưa được theo dõi. Dùng `git ls-files -- docs/` để xem danh sách trong index. Ví dụ, thay đổi ở `docs/tien_do/update.md` vẫn xuất hiện trong diff. File mới nằm trong thư mục bị bỏ qua cần được chọn riêng bằng `git add -f -- <đường-dẫn>` sau khi rà soát nội dung.
- **Vì sao liên kết đúng trên máy vẫn có thể gãy khi commit?** Git lấy nội dung từ index. Sau `git mv`, file đích đã được đưa vào index nhưng tài liệu trỏ đến nó có thể vẫn dùng đường dẫn cũ trong index. So sánh `git diff` với `git diff --cached` và kiểm tra cả đích liên kết lẫn file chứa liên kết.

- **Tại sao tách `test_repo_setup.py` vào `backend/tests/unit/`?** Test này chỉ đọc cấu trúc thư mục và gọi lệnh `git` chỉ đọc, chạy hết trong ~0.18 giây mà không cần PostgreSQL hay mạng — hoàn toàn khớp định nghĩa `tests/unit/`.

**File và đoạn code liên quan:**
- [.gitignore](../../.gitignore) — quy tắc bỏ qua bí mật, môi trường và thư mục cục bộ (`docs/`, `.agents/`)
- [AGENTS.md](../../AGENTS.md) — quy tắc làm việc ở thư mục gốc
- [backend/tests/unit/test_repo_setup.py](../../backend/tests/unit/test_repo_setup.py) — 3 unit test khóa khung repo và quy tắc chống lộ bí mật

**Lợi ích thực tế và đánh đổi / giới hạn:**
- **Lợi ích:** Cây Git sạch rõ ràng, dễ kiểm tra diff cho từng chức năng sau này; có chốt chặn tự động nếu ai đó vô tình xóa quy tắc `.env` trong `.gitignore` hoặc commit nhầm file `.key`/`.pem`.
- **Đánh đổi / giới hạn:** Giữ `docs/` trong `.gitignore` khiến file mới tạo trong `docs/` mặc định không hiện ở `git status` — người phát triển cần nhớ dùng `git add -f` nếu muốn đưa một tài liệu mới vào Git. Kiểm tra sâu hơn (file `_old/_copy/_final`, cấm import trong `algorithms/`) sẽ được bổ sung ở mục `B.1` (`scripts/check_structure.py`).

**Lỗi thường gặp cần tránh:**
- Tưởng rằng chỉ cần thêm tên file vào `.gitignore` là Git tự xóa file đã commit trước đó khỏi lịch sử (sai: muốn ngừng theo dõi file đã commit mà vẫn giữ file trên máy phải dùng `git rm --cached <file>`).
- Quên dấu `!` ở `!.env.example` sau dòng `.env.*` → khiến `.env.example` cũng bị bỏ qua.

**Tự kiểm tra:**
1. Chạy `git check-ignore -v --no-index .env` và `git check-ignore -v --no-index .env.example`, giải thích vì sao lệnh thứ hai cho thấy quy tắc phủ định `!`.
2. Giải thích vì sao sửa `docs/tien_do/update.md` vẫn hiện trong `git status` dù `.gitignore` có dòng `docs/`.
3. Chạy `pytest -v tests/unit/test_repo_setup.py` trong `backend/` để xác nhận 3/3 ca đạt. Liên hệ [quy chuẩn học tập](../chung/quy_tac.md#p1-3-lo-trinh) — Giai đoạn 0: Nền tảng phát triển phần mềm.

## 11. Dựng môi trường từ thư mục clone sạch, thư mục rỗng trong Git và kiểm thử `README.md` — mục 1.10 (2026-12-21)

**Kiến thức / chủ đề kỹ thuật:** Vì sao Git không lưu thư mục rỗng (`.gitkeep` / `README.md` giữ thư mục), khác biệt `npm ci` vs `npm install`, cách kiểm chứng thực nghiệm hướng dẫn cài đặt (NFR-08) trên bản `git clone` sạch, và kiểm thử tự động liên kết tài liệu.

**Kiến thức cần biết trước:** `git clone`, `npm ci`, `package-lock.json`, `venv`, Docker Compose, Next.js `build` vs `dev`/`start`.

**So sánh cũ vs mới:**
- **Cách cũ (trước mục 1.10):** `README.md` chỉ hướng dẫn Backend FastAPI và PostgreSQL, chưa có bước cài/chạy Frontend Next.js, thiếu tuyên bố công cụ không chính thức, còn liên kết gãy tới `quy_tac_cau_truc_thu_muc.md` ở gốc, và chưa từng chạy thử trên một thư mục `git clone` sạch — dẫn tới lỗi ẩn: thư mục `data/` và `scripts/` biến mất khi người khác clone repo, làm `test_repo_setup.py` báo lỗi ngay lúc chạy `pytest`.
- **Cách mới (sau mục 1.10):**
  1. [README.md](../../README.md) có tuyên bố công cụ không chính thức ngay đầu trang, hướng dẫn 4 bước liền mạch (PostgreSQL → Backend → Frontend → Xác minh) và toàn bộ liên kết đều trỏ tới file đang tồn tại.
  2. [data/imports/README.md](../../data/imports/README.md) (tận dụng đúng ngoại lệ `!/data/imports/**/README.md` sẵn có trong `.gitignore`) và [scripts/.gitkeep](../../scripts/.gitkeep) giúp mọi bản `git clone` sạch tự động có đủ thư mục khung `data/` và `scripts/` mà không phải sửa yếu test cũ.
  3. [backend/tests/unit/test_readme_setup.py](../../backend/tests/unit/test_readme_setup.py) tự động khóa tuyên bố không chính thức, danh sách lệnh dựng cốt lõi và kiểm tra 0 liên kết file tương đối bị gãy.

**Bản chất và nguyên lý hoạt động:**
- **Git chỉ theo dõi file (blob), không theo dõi thư mục rỗng:** Cây đối tượng của Git (`tree`) chỉ tồn tại khi bên trong có ít nhất một file. Vì vậy một test vượt qua trên máy tác giả (nơi đã `mkdir data scripts` từ trước) vẫn có thể **thất bại ngay lập tức trên máy người khác sau khi `git clone`** — đó là lý do kiểm chứng trên thư mục clone sạch cực kỳ giá trị.
- **`npm ci` vs `npm install` trong hướng dẫn dựng môi trường:** `npm ci` (clean install) cài chính xác phiên bản đã khóa trong `frontend/package-lock.json`, xóa `node_modules` cũ nếu có và **không** tự sửa `package-lock.json` → bảo đảm môi trường lặp lại 100% giữa các máy, khác với `npm install` có thể cập nhật lockfile ngoài ý muốn.
- **Đọc HTML UTF-8 trong PowerShell 5.1:** Khi kiểm tra trang tiếng Việt qua `Invoke-WebRequest` trong Windows PowerShell 5.1, thuộc tính `.Content` đôi khi giải mã sai bảng mã mặc định; đọc qua `[System.Text.Encoding]::UTF8.GetString($resp.RawContentStream.ToArray())` luôn giữ đúng dấu tiếng Việt.

**File và đoạn code liên quan:**
- [README.md](../../README.md) — tuyên bố công cụ không chính thức và quy trình dựng 4 bước
- [docs/health.md](../health.md) — cập nhật bằng chứng kiểm chứng trên PostgreSQL thật
- [data/imports/README.md](../../data/imports/README.md) & [scripts/.gitkeep](../../scripts/.gitkeep) — giữ khung thư mục khi clone sạch
- [backend/tests/unit/test_readme_setup.py](../../backend/tests/unit/test_readme_setup.py) — 3 unit test khóa README và liên kết

**Lợi ích thực tế và đánh đổi / giới hạn:**
- **Lợi ích:** Người mới làm theo đúng `README.md` trên thư mục sạch dựng được đủ DB + Backend + Frontend và chạy xanh `27/27` backend + `8/8` Node trong `70.3` giây (`1.17` phút).
- **Đánh đổi / giới hạn:** `test_readme_setup.py` kiểm tra hợp đồng văn bản và liên kết trong `README.md`, không tự động clone/build mỗi lần chạy `pytest` (vì quá chậm cho unit test); khi đổi lệnh dựng lớn vẫn cần chạy lại bài kiểm tra clone sạch.

**Lỗi thường gặp cần tránh:**
- Đổi vị trí hoặc xóa file tài liệu nhưng quên cập nhật liên kết trong `README.md` (giờ đã có `test_readme_relative_file_links_exist` bắt lỗi ngay).
- Chỉ test trên thư mục đang làm việc (vốn có sẵn `.venv`, `node_modules`, thư mục rỗng) rồi tưởng người khác clone về cũng chạy được.

**Tự kiểm tra:**
1. Giải thích vì sao một thư mục rỗng tạo bằng `mkdir` không xuất hiện trong `git status` và làm thế nào để Git giữ thư mục đó.
2. Nêu 2 điểm khác nhau giữa `npm ci` và `npm install`.
3. Chạy `pytest -v tests/unit/test_readme_setup.py` trong `backend/`, rồi thử sửa tạm 1 link trong `README.md` sang tên file không tồn tại để thấy test lập tức báo `FAILED`. Liên hệ [quy chuẩn học tập](../chung/quy_tac.md#p1-3-lo-trinh) — Giai đoạn 0 và Giai đoạn 10.

## 12. Kiểm thử E2E nghiệm thu Phase 1 bằng Playwright trên môi trường cô lập (2026-12-21)

**Kiến thức / chủ đề kỹ thuật:** Kiểm thử End-to-End (E2E) trên trình duyệt thật (Playwright Chromium), cô lập hoàn toàn môi trường test (project Docker Compose riêng, cổng riêng, mật khẩu ngẫu nhiên trong bộ nhớ), kiểm chứng soft refresh `router.refresh()` của Next.js App Router và quản lý vòng đời tiến trình con trên Windows.

**Kiến thức cần biết trước:** Server Component vs Client Component (`RefreshButton.tsx`), `useRouter().refresh()`, Docker Compose project name (`-p`), `child_process.spawn` / `execFileSync` trong Node.js, HTTP 200/404/503.

**So sánh cũ vs mới:**
- **Cách cũ (trước khi có Playwright E2E):** Dự án đã có test đơn vị (`tests/unit`, `api.test.mjs` giả lập `fetch`), test hợp đồng API (`tests/api`) và test tích hợp DB (`tests/integration`), nhưng **chưa có bài test tự động mở trình duyệt thật** để bấm nút **Kiểm tra lại** và quan sát giao diện chuyển đổi trực tiếp qua 4 trạng thái (DB bật → DB tắt → DB bật lại → FastAPI tắt). Ngoài ra, thử nghiệm thủ công trên cổng dev (`5432`/`8000`/`3000`) dễ đụng container hoặc làm mất dữ liệu volume `a9e_pgdata` đang dùng.
- **Cách mới (sau khi thêm Playwright E2E):**
  1. [frontend/playwright.config.ts](../../frontend/playwright.config.ts) và [frontend/e2e/phase1-health.spec.ts](../../frontend/e2e/phase1-health.spec.ts) dựng một **stack E2E riêng hoàn toàn** (`docker compose -p a9e-e2e`, cổng `55432`/`18000`/`13000`, DB/user `endfield_e2e`, mật khẩu ngẫu nhiên bằng `crypto.randomBytes(16)` được sinh riêng cho lần chạy).
  2. Chromium thật mở trang chủ, kiểm tra văn bản/trạng thái từng dòng dịch vụ, **bấm nút `Kiểm tra lại`** thật để xác minh: (a) `router.refresh()` cập nhật Server Component mà **không** reload cứng trang, (b) tắt DB → 503 an toàn + UI báo mất kết nối PostgreSQL trong khi FastAPI vẫn hoạt động, (c) bật lại DB → giữ nguyên `alembic_version` (`3d165599b720`) + tự phục hồi 200 và UI không cần restart backend, (d) tắt FastAPI → UI không sập và báo PostgreSQL `Chưa xác định`.
  3. `afterAll` tự dừng cây tiến trình Next.js/Uvicorn và chạy `docker compose -p a9e-e2e down -v` xóa sạch container/network/volume riêng, không chạm tới dữ liệu dev.

**Bản chất và nguyên lý hoạt động:**
- **Cô lập bằng `docker compose -p a9e-e2e`:** Tham số `-p` đổi tên project Compose nên Docker tạo network (`a9e-e2e_default`), container (`a9e-e2e-db-1`) và volume (`a9e-e2e_pgdata`) hoàn toàn tách biệt khỏi `a9e` dù dùng chung duy nhất 1 file [docker-compose.yml](../../docker-compose.yml).
- **Chứng minh `router.refresh()` là soft refresh (không reload cứng):** Trong ca test 2, Playwright gắn một biến tạm `window.__e2eSoftRefreshMarker = "preserved"` trên trình duyệt trước khi bấm nút **Kiểm tra lại**, rồi đọc lại sau khi nút hoàn tất. Nếu trình duyệt reload cứng như F5, đối tượng `window` bị khởi tạo lại và marker sẽ thành `undefined`; việc marker giữ nguyên `"preserved"` chứng minh Next.js chỉ cập nhật RSC payload tại chỗ.
- **Vì sao cần `taskkill /PID <pid> /T /F` trên Windows và chạy trực tiếp `node_modules/next/dist/bin/next`?** Nếu chạy `npm run start` qua `cmd.exe`, gọi `proc.kill()` mặc định chỉ giết shell cha mà bỏ lại tiến trình `node` con đang chiếm cổng `13000`. Chạy trực tiếp file binary `next` bằng `process.execPath` kết hợp `taskkill /T /F` đảm bảo giải phóng cổng sạch sẽ.
- **Vì sao dùng `test.describe.serial` và `workers: 1`?** 5 ca test chia sẻ một vòng đời hạ tầng thực tế theo đúng trình tự chuyển trạng thái (`Khỏe → Tắt DB → Bật lại DB → Tắt FastAPI`), nên phải chạy tuần tự trên 1 worker để không xung đột trạng thái DB.
- **Tách 2 project `chromium` (ngầm) vs `chromium-headed` (`slowMo: 500ms`) — so sánh cũ vs mới:**
  - *Cách cũ:* Chỉ có 1 project `chromium` (`headless: true`); nếu cố đọc `process.argv.includes("--headed")` trong `playwright.config.ts` để bật `slowMo` thì **worker child process của Playwright không nhận cờ CLI `--headed` trong `process.argv`**, nên `slowMo` không được áp dụng thật khi chạy.
  - *Cách mới:* Khai báo 2 project tường minh trong [playwright.config.ts](../../frontend/playwright.config.ts) (`chromium` với `headless: true`; `chromium-headed` với `headless: false, launchOptions: { slowMo: 500 }`) và gắn 2 script riêng trong [package.json](../../frontend/package.json): `npm run test:e2e` (chọn `--project=chromium`) và `npm run test:e2e:headed` (chọn `--project=chromium-headed`). Cách này hoạt động giống hệt nhau trên Windows PowerShell, macOS và Linux mà không cần cài thêm `cross-env`, đồng thời áp dụng `slowMo: 500ms` chắc chắn trong worker.

**File và đoạn code liên quan:**
- [frontend/package.json](../../frontend/package.json) — thêm devDependency `@playwright/test` và script `test:e2e`
- [frontend/playwright.config.ts](../../frontend/playwright.config.ts) — cấu hình Playwright (`workers: 1`, `chromium`, `chromium-headed`, `retries: 0`)
- [frontend/e2e/phase1-health.spec.ts](../../frontend/e2e/phase1-health.spec.ts) — harness môi trường cô lập và 5 kịch bản nghiệm thu Phase 1
- [frontend/.gitignore](../../frontend/.gitignore) & [frontend/eslint.config.mjs](../../frontend/eslint.config.mjs) — bỏ qua thư mục kết quả test Playwright

**Lợi ích thực tế và đánh đổi / giới hạn:**
- **Lợi ích:** Nghiệm thu tự động bằng 1 lệnh (`npm run test:e2e`) toàn bộ chuỗi tích hợp thật từ trình duyệt → Next.js → FastAPI → PostgreSQL, lấp kín khoảng trống cuối cùng của Phase 1 mà không ảnh hưởng môi trường dev.
- **Đánh đổi / giới hạn:** Chạy chậm hơn unit/API test (~31 giây do phải dựng PostgreSQL, chạy Alembic, bật Uvicorn/Next.js và tắt/bật DB thật); yêu cầu Docker Desktop đang chạy và đã tải trình duyệt Chromium (`npx playwright install chromium`).

**Lỗi thường gặp cần tránh:**
- Dùng chung tên project Compose hoặc chung cổng `5432`/`8000`/`3000` giữa E2E và dev → gây xung đột cổng hoặc vô tình chạy `down -v` xóa mất dữ liệu dev.
- Quên chạy `npm run build` sau khi sửa code frontend (trước khi `next start` chạy trong E2E) → E2E sẽ test nhầm bản build `.next` cũ.
- Quên `afterAll` dọn tiến trình và volume khi test lỗi giữa chừng → làm rò rỉ container/cổng cho lần chạy sau.

**Tự kiểm tra:**
1. Giải thích vì sao chạy `docker compose -p a9e-e2e down -v` không xóa mất volume `a9e_pgdata` của môi trường dev.
2. Giải thích cách ca test 2 trong [phase1-health.spec.ts](../../frontend/e2e/phase1-health.spec.ts) phân biệt `router.refresh()` với reload cứng trình duyệt.
3. Chạy `npm run test:e2e` trong `frontend/` rồi kiểm tra `docker ps -a --filter name=a9e-e2e` và `docker volume ls --filter name=a9e-e2e` đều trống. Liên hệ [quy chuẩn học tập](../chung/quy_tac.md#p1-3-lo-trinh) — Giai đoạn 2 và Giai đoạn 10.

## 13. Kiểm tra cấu trúc bằng Git và AST — B.1 (2026-12-21)

Trước B.1, `test_repo_setup.py` kiểm tra các file bắt buộc và tên file nhạy cảm trên repo thật. Việc phát hiện bản sao và import trái tầng còn phụ thuộc vào người rà soát. Nay [check_structure.py](../../scripts/check_structure.py) gom các lỗi để người sửa thấy đường dẫn và dòng import trong một lần chạy.

1. **Git index và bản làm việc.** `git ls-files --cached` liệt kê tên file trong index, kể cả khi đã xóa bản trên đĩa mà chưa stage thao tác xóa. Vì vậy, kiểm tra tên môi trường phải đi trước kiểm tra file tồn tại. `--others --exclude-standard` bổ sung file mới và bỏ qua thư mục như `node_modules/`. Dấu phân cách NUL (`-z`) giữ nguyên tên có khoảng trắng và dấu tiếng Việt.
2. **Cây cú pháp Python (AST).** `check_imports` phân tích mã nguồn thành cây, duyệt `Import` và `ImportFrom` cả bên trong hàm. Ví dụ, trong `app.algorithms.score`, `from .. import models as m` trỏ đến `app.models`. Tên bí danh không đổi nguồn phụ thuộc. Dòng chú thích ghi cùng câu lệnh không tạo nút import. Script không thực thi module.
3. **Giới hạn.** Kiểm tra tĩnh không lần theo import động hoặc phụ thuộc gián tiếp. Nếu chỉ stage một phần file, nội dung Python đang kiểm tra có thể khác nội dung sắp commit. Đối chiếu thêm `git diff --cached`.

**Tự kiểm tra.** Chạy `python scripts/check_structure.py` từ gốc repo. Trong [test mẫu](../../backend/tests/unit/test_check_structure.py), giải thích vì sao một blob rỗng gắn với tên file trong index vẫn gây lỗi, còn chuỗi chứa `import httpx` lại đạt. Thử tự viết lại bước duyệt AST theo [nguyên tắc học tập](../chung/quy_tac.md#p1-2-nguyen-tac).

## 13. Thiết kế 3 bảng nền tảng `game_versions`, `data_sources`, `sync_runs` và migration đầu tiên — mục 2.1 (2026-12-21)

**Kiến thức / chủ đề kỹ thuật:** Thiết kế schema PostgreSQL thực chiến (kiểu dữ liệu `UUID`, `TEXT`, `TIMESTAMPTZ`, ràng buộc `UNIQUE`/`CHECK`/`FK ON DELETE RESTRICT`, đánh chỉ mục khóa ngoại), ánh xạ SQLAlchemy 2.0 `Mapped`/`mapped_column`, đăng ký metadata cho Alembic autogenerate và kiểm thử ràng buộc DB bằng savepoint (`begin_nested()`).

**Kiến thức cần biết trước:** Primary key / Foreign key, `Base.metadata`, `alembic revision --autogenerate`, `upgrade`/`downgrade`, transaction & rollback trong PostgreSQL.

**So sánh cũ vs mới:**
- **Cách cũ (cuối Phase 1):** Database chỉ có duy nhất bảng `alembic_version` với revision gốc rỗng `3d165599b720`; thư mục `backend/app/models/` trống hoàn toàn và `backend/alembic/env.py` chưa import module model nào. Chưa có nơi lưu phiên bản dữ liệu, nguồn gốc dữ liệu hay lịch sử nhập lô.
- **Cách mới (sau mục 2.1):**
  1. Tạo 3 model ORM tách file theo trách nhiệm tại [game_version.py](../../backend/app/models/game_version.py), [data_source.py](../../backend/app/models/data_source.py), [sync_run.py](../../backend/app/models/sync_run.py) và gom xuất tại [models/__init__.py](../../backend/app/models/__init__.py).
  2. [alembic/env.py](../../backend/alembic/env.py) thêm `import app.models` để nạp toàn bộ bảng vào `Base.metadata`, sinh migration [b4eb30e93ab3_add_versions_sources_sync_runs.py](../../backend/alembic/versions/b4eb30e93ab3_add_versions_sources_sync_runs.py) chạy sạch 2 chiều `upgrade`/`downgrade`.
  3. [test_version_source_models.py](../../backend/tests/integration/test_version_source_models.py) kiểm chứng trực tiếp trên PostgreSQL thật mọi ràng buộc `UNIQUE`, `CHECK`, `FK ON DELETE RESTRICT`, 3 index và `downgrade`.

**Bản chất và nguyên lý hoạt động:**
- **Chọn kiểu dữ liệu PostgreSQL chuẩn:**
  - `Text` thay vì `VARCHAR(255)`: trong PostgreSQL hiệu năng như nhau nhưng không áp giới hạn độ dài tùy tiện.
  - `DateTime(timezone=True)` (`TIMESTAMPTZ`): luôn lưu mốc thời gian có múi giờ, tránh lệch giờ khi chạy giữa Windows cục bộ và server UTC.
  - `default=` vs `server_default=`: `default` chạy ở phía Python khi tạo object ORM; `server_default=text("false")` / `func.now()` gắn trực tiếp `DEFAULT` vào DDL của PostgreSQL, nên kể cả khi chèn bằng SQL thuần hay script importer vẫn có giá trị mặc định đúng.
- **Tại sao phải tự tạo `Index` cho các cột khóa ngoại trên `sync_runs`?** PostgreSQL **không** tự đánh index cho cột `FOREIGN KEY` (khác với `PRIMARY KEY` và `UNIQUE`). Nếu thiếu `ix_sync_runs_data_source_id` và `ix_sync_runs_game_version_id`, mọi truy vấn `JOIN` hoặc kiểm tra `ON DELETE RESTRICT` khi xóa nguồn/phiên bản đều phải quét toàn bảng (`Seq Scan`). Thêm `ix_sync_runs_started_at` phục vụ sắp xếp mới nhất trước ở API `GET /sync/runs` (`2.19`).
- **Tại sao `sync_runs.game_version_id` cho phép `NULL` còn `data_source_id` thì `NOT NULL`?** Theo mục `2.10`, khi một lô nhập lỗi ngay từ bước đọc/validate trước khi tạo được `game_version`, hệ thống vẫn phải ghi được bản ghi `sync_runs` với `status='failed'` và `error_summary` bên ngoài giao dịch đã rollback.
- **Tại sao chọn `ON DELETE RESTRICT` thay vì `CASCADE`?** Lịch sử nhập lô (`sync_runs`) và nguồn dữ liệu (`data_sources`) là vết kiểm toán; `RESTRICT` ngăn vô tình xóa một nguồn hoặc phiên bản khi vẫn còn lịch sử tham chiếu.
- **Kỹ thuật `with session.begin_nested():` (SAVEPOINT) trong test:** Trong PostgreSQL, khi một câu SQL gây `IntegrityError`, toàn bộ transaction hiện tại bị đánh dấu *aborted* cho tới khi `ROLLBACK`. Bọc từng ca gây lỗi bằng `session.begin_nested()` tạo một `SAVEPOINT` để chỉ rollback đúng câu lệnh lỗi đó mà vẫn giữ nguyên dữ liệu đã chuẩn bị trước đó cho các assertion tiếp theo trong cùng test.

**File và đoạn code liên quan:**
- [backend/app/models/game_version.py](../../backend/app/models/game_version.py), [data_source.py](../../backend/app/models/data_source.py), [sync_run.py](../../backend/app/models/sync_run.py), [__init__.py](../../backend/app/models/__init__.py)
- [backend/alembic/env.py](../../backend/alembic/env.py) và [b4eb30e93ab3_add_versions_sources_sync_runs.py](../../backend/alembic/versions/b4eb30e93ab3_add_versions_sources_sync_runs.py)
- [backend/tests/integration/test_version_source_models.py](../../backend/tests/integration/test_version_source_models.py)

**Lợi ích thực tế và đánh đổi / giới hạn:**
- **Lợi ích:** Thiết lập nền móng phiên bản (`is_sample`) và truy vết nguồn gốc dữ liệu đúng chuẩn D1; mọi bảng Catalog tiếp theo (`2.2`–`2.5`) đều kế thừa trực tiếp khóa ngoại tới `game_versions` và `data_sources`.
- **Đánh đổi / giới hạn:** Không khóa cứng enum `status`/`kind` bằng kiểu `ENUM` của PostgreSQL ở bước này vì đặc tả chưa chốt hết toàn bộ giá trị trạng thái (dùng `Text` + `CHECK` không rỗng giúp dễ mở rộng không cần migration phức tạp). Ngoài ra, thêm revision mới làm đổi `head` từ `3d165599b720` sang `b4eb30e93ab3`, nên ca số 4 của E2E Phase 1 (đang so cứng baseline) cần được cập nhật riêng khi duyệt.

**Lỗi thường gặp cần tránh:**
- Quên import model mới vào `alembic/env.py` → `alembic revision --autogenerate` sinh migration rỗng.
- Quên `ondelete="RESTRICT"` hoặc quên tạo index cho cột FK.
- Quên `session.begin_nested()` khi test nhiều `pytest.raises(IntegrityError)` liên tiếp trong cùng một PostgreSQL `Session` → gặp `PendingRollbackError` ở ca thứ hai.

**Tự kiểm tra:**
1. Giải thích sự khác nhau giữa `default=False` và `server_default=text("false")` trong `GameVersion.is_sample`.
2. Giải thích vì sao PostgreSQL cần tạo thủ công `ix_sync_runs_data_source_id` dù cột đó đã có `ForeignKey`.
3. Chạy `pytest -v tests/integration/test_version_source_models.py tests/integration/test_migrations.py` từ `backend/` (khi PostgreSQL đang chạy) để quan sát cả 4 ca ràng buộc và kiểm tra 2 chiều `upgrade`/`downgrade`. Liên hệ [quy_tac.md](../chung/quy_tac.md) — Giai đoạn 5 và Giai đoạn 6.

## 14. Tách danh tính nhân vật (`operators`) khỏi dữ liệu theo phiên bản (`operator_versions`) — mục 2.2 (2026-12-21)

**Kiến thức / chủ đề kỹ thuật:** Mô hình hóa dữ liệu theo phiên bản (identity table vs versioned snapshot table), `UniqueConstraint` tổ hợp `(operator_id, game_version_id)`, composite index theo thứ tự cột lọc (`game_version_id, rarity, element, profession`), và regex CHECK constraint trong PostgreSQL (`!~ '\s'`).

**Kiến thức cần biết trước:** Khóa chính UUID, khóa ngoại `ON DELETE RESTRICT`, chỉ mục đơn vs chỉ mục tổ hợp (composite index — quy tắc leftmost prefix).

**So sánh cũ vs mới:**
- **Cách cũ (sau mục 2.1):** Database mới có 3 bảng khung phiên bản/nguồn (`game_versions`, `data_sources`, `sync_runs`), chưa có bảng lưu nhân vật. Nếu gộp thẳng thuộc tính nhân vật (rarity, element, profession...) vào một bảng `operators` duy nhất thì mỗi khi game ra bản cập nhật mới sẽ ghi đè dữ liệu cũ, làm mất lịch sử và dễ làm gãy tham chiếu roster của người chơi.
- **Cách mới (sau mục 2.2):**
  1. [backend/app/models/operator.py](../../backend/app/models/operator.py) tách rõ 2 bảng:
     - `operators`: giữ danh tính ổn định (`id`, `external_id` duy nhất toàn cục, `first_seen_version_id`). Roster ở Phase 3 sẽ trỏ vào `operators.id` nên đổi phiên bản game không làm mất roster người chơi.
     - `operator_versions`: giữ thuộc tính theo từng phiên bản (`operator_id`, `game_version_id`, `data_source_id`, `rarity`, `element`, `profession`, `weapon_type`, `availability` ∈ `{'active', 'removed'}`), khóa duy nhất theo cặp `(operator_id, game_version_id)`.
  2. Migration [e165106788b4_add_operators_and_operator_versions.py](../../backend/alembic/versions/e165106788b4_add_operators_and_operator_versions.py) tạo đồng thời 2 bảng, ràng buộc và 3 index; `downgrade` chỉ gỡ phần `2.2`, giữ nguyên 3 bảng của `2.1`.
  3. [test_operator_models.py](../../backend/tests/integration/test_operator_models.py) kiểm chứng đủ 4 khía cạnh: 1 nhân vật sống qua nhiều phiên bản (`active` → `removed`), UNIQUE toàn cục & tổ hợp, CHECK + `ON DELETE RESTRICT`, và index + `downgrade`.

**Bản chất và nguyên lý hoạt động:**
- **Quy tắc Leftmost Prefix của Composite Index:** Trong `operator_versions`, ta tạo `UniqueConstraint("operator_id", "game_version_id")` (tự sinh B-tree index bắt đầu bằng `operator_id`) và `Index("ix_operator_versions_version_filters", "game_version_id", "rarity", "element", "profession")`:
  - Truy vấn theo `operator_id` dùng ngay unique index (vì `operator_id` là cột đầu).
  - Truy vấn lọc danh sách theo phiên bản (`WHERE game_version_id = ... AND rarity = ... AND element = ...`) dùng `ix_operator_versions_version_filters` — và index này kiêm luôn vai trò FK index cho `game_version_id` nên không cần tạo thêm index trùng thừa chỉ cho `(game_version_id)`!
  - Riêng `data_source_id` chưa đứng đầu index nào nên cần index riêng `ix_operator_versions_data_source_id`.
- **Vì sao kiểm tra `availability IN ('active', 'removed')` bằng CHECK nhưng chưa khóa `element`/`profession`?** `active`/`removed` đã được đặc tả v3 mục 4.2 quy định rõ; còn danh mục vai trò/nguyên tố thực tế thuộc quyết định `D2` chưa chốt nên chỉ dùng `Text` + CHECK không rỗng để tránh đoán dữ liệu game.
- **Regex CHECK `external_id !~ '\s'`:** Toán tử `!~` của PostgreSQL từ chối bất kỳ ký tự khoảng trắng nào ngay ở tầng database, khóa cứng quy ước `external_id` không có dấu cách dù dữ liệu được nhập từ ORM, CLI hay SQL trực tiếp.

**File và đoạn code liên quan:**
- [backend/app/models/operator.py](../../backend/app/models/operator.py) và [backend/app/models/__init__.py](../../backend/app/models/__init__.py)
- [backend/alembic/versions/e165106788b4_add_operators_and_operator_versions.py](../../backend/alembic/versions/e165106788b4_add_operators_and_operator_versions.py)
- [backend/tests/integration/test_operator_models.py](../../backend/tests/integration/test_operator_models.py)

**Lợi ích thực tế và đánh đổi / giới hạn:**
- **Lợi ích:** Hỗ trợ đồng thời nhiều phiên bản dữ liệu (mẫu và thật), giữ ổn định roster qua các bản cập nhật và sẵn sàng cho lọc đa tiêu chí ở mục `2.15`.
- **Đánh đổi / giới hạn:** Tên hiển thị đa ngôn ngữ (`operator_localizations`) và chỉ số theo cấp (`operator_stats`) được tách sang mục `2.3` để mỗi migration gọn và dễ kiểm chứng.

**Lỗi thường gặp cần tránh:**
- Tạo thêm index đơn `(game_version_id)` trùng tiền tố với `(game_version_id, rarity, element, profession)` → tốn dung lượng ghi không cần thiết.
- Quên ràng buộc `UNIQUE(operator_id, game_version_id)` → một nhân vật có thể bị nhập trùng 2 dòng trong cùng một phiên bản, làm sai điểm và danh sách catalog.

**Tự kiểm tra:**
1. Giải thích vì sao `operator_versions` không cần tạo thêm index riêng cho `(operator_id)` và `(game_version_id)` mà vẫn đảm bảo đủ FK index cho cả 3 khóa ngoại.
2. Giải thích vì sao một nhân vật có `availability = 'removed'` ở phiên bản `V2` vẫn giữ được dữ liệu ở phiên bản `V1` mà không bị xóa khỏi bảng `operators`.
3. Chạy `pytest -v tests/integration/test_operator_models.py` trong `backend/` để xem cả 4 ca ràng buộc đạt trên PostgreSQL thật. Liên hệ [quy_tac.md](../chung/quy_tac.md) — Giai đoạn 5 và Giai đoạn 6.

## 14. Đọc Alembic head trong E2E sau mục 2.1 (2026-12-21)

Ca 4 trong [phase1-health.spec.ts](../../frontend/e2e/phase1-health.spec.ts) kiểm tra PostgreSQL giữ được revision qua một lần dừng và bật lại. Trước đây, test luôn đòi baseline `3d165599b720`. Sau mục 2.1, DB đã nâng cấp đúng lên `b4eb30e93ab3` nhưng phép so sánh với baseline vẫn thất bại.

Trong `beforeAll`, Playwright dùng Python của backend để gọi `ScriptDirectory.from_config(...).get_current_head()` từ thư mục `backend/`. Alembic đọc các file migration để xác định đích. Test lưu đích đó vào `expectedHead` trước khi chạy `upgrade head`. Sau `stop/start`, ca 4 đọc `version_num` từ bảng `alembic_version` bằng SQL và so sánh chính xác với đích đã lưu.

Nếu chỉ lấy kỳ vọng từ DB trước khi dừng, một DB giữ nguyên revision lỗi thời vẫn có thể qua test. Dùng hai nguồn độc lập tránh được trường hợp đó. Đổi lại, bộ test khởi động thêm một tiến trình Python và yêu cầu đúng một head. Phép so sánh revision không xác minh từng cột hoặc ràng buộc.

**Tự kiểm tra.** Chạy `.\.venv\Scripts\python.exe -m alembic heads` tại `backend/` rồi chạy `npm run test:e2e` tại `frontend/`. Dự đoán kết quả ca 4 nếu bảng phiên bản bị trống sau khi bật lại DB. Xem [nguyên tắc so sánh trước và sau](../chung/quy_tac.md#p1-2-nguyen-tac).

## 15. Mục 2.3 — Tách bản dịch và chỉ số theo phiên bản (2026-12-23)

**Kiến thức nền.** Xem giai đoạn 5 và 6 trong [quy tắc học tập](../chung/quy_tac.md). Khóa chính UUID nhận diện một dòng. Khóa ngoại kiểm tra dòng cha có tồn tại. Hai dòng có UUID khác nhau vẫn có thể mô tả cùng một cấp, nên cần thêm khóa duy nhất theo cặp cột nghiệp vụ.

**Trước và sau.** Ở 2.2, mỗi dòng operator_versions xác định nhân vật, phiên bản game và nguồn. Nếu đặt cả locale lẫn level lên cùng một dòng chi tiết, hai ngôn ngữ và ba cấp sẽ cần sáu dòng lặp lại tên và chỉ số. Ở 2.3, [operator_detail.py](../../backend/app/models/operator_detail.py) tách hai quan hệ một-nhiều. Cùng ví dụ chỉ cần hai bản dịch và ba dòng chỉ số. Khi đọc đồng thời hai bảng cần lọc đúng locale và level để tránh nhân số dòng khi JOIN.

**Luồng ghi.** Lấy id của operator_versions rồi gán vào operator_version_id ở bảng con. PostgreSQL từ chối khóa cha không tồn tại và chặn xóa cha còn chi tiết bằng RESTRICT. UNIQUE ghép id này với locale hoặc level nên các phiên bản khác vẫn dùng lại được cùng ngôn ngữ và cấp. Ràng buộc ở DB bảo vệ cả khi hai giao dịch ghi đồng thời. CHECK level >= 1 loại cấp 0 và cấp âm, còn NOT NULL ngăn bỏ trống cấp vì CHECK riêng lẻ có thể chấp nhận NULL.

**Ánh xạ.** Python dành riêng từ def nên thuộc tính defense ánh xạ tới cột "def". NUMERIC giữ phần thập phân qua Decimal. NULL phân biệt chỉ số chưa biết với số 0. JSONB lưu phần mở rộng, chưa kiểm tra cấu trúc từng khóa. Chỉ mục (locale, name) hỗ trợ tra cứu theo ngôn ngữ và tên, đổi lại mỗi lần ghi phải cập nhật thêm chỉ mục. Chưa đo hiệu năng. Locale được so sánh theo giá trị lưu, chưa chuẩn hóa chữ hoa và chữ thường.

**Tự kiểm tra.** Tại backend chạy `.\.venv\Scripts\python.exe -m pytest tests/integration/test_operator_details.py -v`. Đọc tên constraint trong từng lỗi dự kiến. Thử giải thích vì sao đổi tên hiển thị vẫn bị chặn khi trùng locale, còn đổi phiên bản thì hợp lệ. Đối chiếu migration d41c1adf4844 với model và dự đoán bảng nào còn lại sau khi hạ về e165106788b4.
