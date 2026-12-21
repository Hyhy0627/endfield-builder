# Quy tắc học tập và nhật ký thay đổi dự án

> **Dự án:** Arknights: Endfield AI Team Builder  
> **Mục tiêu tài liệu:** Hợp nhất bộ quy chuẩn học tập (lộ trình 10 giai đoạn, nguyên tắc làm chủ kiến thức khi làm việc với AI) và bộ quy chuẩn ghi nhật ký thay đổi mã nguồn vào một nguồn chuẩn duy nhất.

### Bản đồ liên kết tài liệu liên quan

| Tài liệu | Đường dẫn | Vai trò |
|---|---|---|
| Quy chuẩn học tập & nhật ký (file này) | [docs/quy_tac.md](quy_tac.md) | Lộ trình 10 giai đoạn, quy tắc làm việc với AI, mẫu phân tích thay đổi, quy chuẩn ghi nhật ký và bảng tổng quan trạng thái |
| Ghi chép kiến thức thực tế | [docs/learn.md](learn.md) | Nơi ghi các bài kiến thức thực tế cần nắm phát sinh từ từng chức năng/thay đổi |
| Nhật ký thay đổi thực tế | [docs/update.md](update.md) | Lịch sử thay đổi kỹ thuật thực tế của dự án (mới nhất lên trên) |
| Quy tắc làm việc cho AI | [AGENTS.md](../AGENTS.md) | Bản tóm lược bắt buộc áp dụng trong mọi phiên làm việc với AI |
| Quy tắc cấu trúc thư mục | [docs/quy_tac_cau_truc_thu_muc.md](quy_tac_cau_truc_thu_muc.md) | Bản đồ thư mục, chiều phụ thuộc, quy trình tạo file và quy tắc mỗi lần một chức năng |

### Mục lục nhanh

- [PHẦN I. Học tập và làm chủ dự án](#phan-1-hoc-tap)
  - [1. Mục tiêu học tập](#p1-1-muc-tieu)
  - [2. Nguyên tắc học trong quá trình phát triển](#p1-2-nguyen-tac)
  - [3. Lộ trình học từ cơ bản đến nâng cao (Giai đoạn 0–10)](#p1-3-lo-trinh)
  - [4. Hiểu kiến trúc tổng thể của dự án](#p1-4-kien-truc)
  - [5. Cách học khi thêm, sửa, xóa hoặc thay thế code](#p1-5-cach-hoc)
  - [6. Checklist tự đánh giá sau mỗi giai đoạn](#p1-6-checklist)
  - [7. Quy định cập nhật tài liệu học tập](#p1-7-cap-nhat)
  - [8. Tiêu chuẩn hoàn thành dự án về mặt kiến thức](#p1-8-tieu-chuan)
- [PHẦN II. Quy chuẩn nhật ký thay đổi mã nguồn](#phan-2-nhat-ky)
  - [1. Quy định sử dụng](#p2-1-quy-dinh)
  - [2. Nguyên tắc ghi nhật ký](#p2-2-nguyen-tac)
  - [3. Mẫu ghi nhận một lần cập nhật](#p2-3-mau)
  - [4. Quy tắc ghi theo từng loại thay đổi](#p2-4-loai-thay-doi)
  - [5. Quy định riêng cho thay đổi Database](#p2-5-database)
  - [6. Quy định riêng cho API](#p2-6-api)
  - [7. Quy định riêng cho thuật toán và AI](#p2-7-thuat-toan-ai)
  - [8. Quy định riêng cho nguồn dữ liệu chính thức](#p2-8-du-lieu)
  - [9. Phân loại mức độ ảnh hưởng](#p2-9-anh-huong)
  - [10. Tổng quan trạng thái dự án](#p2-10-trang-thai)
  - [11. Ghi chú về lịch sử cập nhật](#p2-11-lich-su)
  - [12. Checklist trước khi kết thúc một lần cập nhật](#p2-12-checklist)

---

<a id="phan-1-hoc-tap"></a>

## PHẦN I. HỌC TẬP VÀ LÀM CHỦ DỰ ÁN

> **Mục tiêu:** Giúp người phát triển hiểu bản chất kiến thức, công nghệ, kiến trúc và từng thay đổi trong code — không chỉ biết chạy ứng dụng hoặc sao chép code do AI tạo ra. Các bài ghi chép kiến thức thực tế phát sinh qua từng chức năng được lưu tại [docs/learn.md](learn.md).

<a id="p1-1-muc-tieu"></a>

### 1. Mục tiêu học tập

Dự án được xây dựng theo kiến trúc:

- **Frontend:** Next.js, React, TypeScript.
- **Backend:** Python, FastAPI.
- **Database:** PostgreSQL.
- **ORM và migration:** SQLAlchemy 2 và Alembic.
- **Validation:** Pydantic.
- **Môi trường phát triển:** Docker.
- **Phương pháp xử lý:** Hybrid — thuật toán đảm nhiệm việc tính toán, đánh giá và xếp hạng đội hình; AI hỗ trợ giải thích kết quả bằng ngôn ngữ tự nhiên.
- **Nguồn dữ liệu:** Chỉ sử dụng API chính thức. Không tự giả định endpoint, không lấy dữ liệu bằng cách vượt cơ chế bảo vệ, không sử dụng cookie hoặc token không được cấp quyền.

#### Kết quả cần đạt

Sau khi hoàn thành từng giai đoạn, người phát triển phải có khả năng:

1. Giải thích ứng dụng được tổ chức thành những thành phần nào.
2. Mô tả được luồng dữ liệu từ giao diện đến backend, database và ngược lại.
3. Tự đọc, sửa và mở rộng code ở mức phù hợp với giai đoạn đã học.
4. Giải thích lý do chọn thư viện, framework, design pattern và thuật toán.
5. Phân biệt lỗi frontend, backend, database, tích hợp dữ liệu và logic tính toán.
6. Viết test để xác nhận thay đổi không làm hỏng chức năng cũ.
7. Đánh giá được một thay đổi là cần thiết, an toàn và có lợi hay không.

---

<a id="p1-2-nguyen-tac"></a>

### 2. Nguyên tắc học trong quá trình phát triển

Không học framework một cách tách rời khỏi sản phẩm. Mỗi khi thêm, sửa, xóa hoặc thay thế code, phải học thông qua chính thay đổi đó.

#### 2.1. Quy trình bắt buộc cho mỗi thay đổi

Trước khi chấp nhận một thay đổi, hãy trả lời các câu hỏi:

1. **Vấn đề:** Code cũ đang thiếu hoặc gặp vấn đề gì?
2. **Kiến thức nền:** Cần hiểu khái niệm nào trước khi đọc thay đổi?
3. **Nguyên lý:** Cơ chế mới hoạt động như thế nào?
4. **Vị trí:** Những file, module, class, function hoặc component nào liên quan?
5. **So sánh:** Code trước và sau khác nhau ở điểm nào?
6. **Lý do:** Vì sao chọn cách triển khai này thay vì cách khác?
7. **Lợi ích:** Thay đổi cải thiện tính đúng đắn, khả năng bảo trì, hiệu năng, bảo mật hay trải nghiệm người dùng như thế nào?
8. **Đánh đổi:** Có nhược điểm, chi phí hoặc giới hạn nào?
9. **Kiểm chứng:** Dùng test, log hoặc thao tác nào để xác nhận thay đổi đúng?
10. **Tự thực hiện:** Có thể tự viết lại một phần mà không nhìn lời giải hay không?

Không chấp nhận lời giải thích kiểu “thêm thư viện để chạy được”. Phải hiểu thư viện giải quyết vấn đề gì và code đang sử dụng nó ở đâu.

#### 2.2. Mẫu phân tích một thay đổi

Khi code thay đổi (thêm mới, sửa đổi hoặc thay thế), kiến thức ghi vào [docs/learn.md](learn.md) phải giải thích **chi tiết bản chất kỹ thuật** (không viết sơ sài kiểu tiêu đề/tóm tắt commit) và bắt buộc làm rõ **so sánh giữa cái cũ và cái mới**. Các ý cần bao quát gồm:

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

#### 2.3. Quy tắc khi AI hỗ trợ viết code

- AI phải giải thích code sau khi tạo hoặc sửa, không chỉ trả về kết quả.
- Không chấp nhận API, endpoint, trường dữ liệu hoặc hành vi của game do AI tự suy đoán.
- Không thêm abstraction, design pattern hoặc dependency nếu chưa có lý do rõ ràng.
- Không thay đổi nhiều module không liên quan trong cùng một lần mà không giải thích.
- Ưu tiên thay đổi nhỏ, có thể kiểm thử và có thể hoàn tác.
- Nếu chưa hiểu code, yêu cầu AI giải thích trước khi tiếp tục mở rộng.
- Người phát triển phải tự kiểm tra diff, chạy test và xác nhận kết quả.

---

<a id="p1-3-lo-trinh"></a>

### 3. Lộ trình học từ cơ bản đến nâng cao

Thứ tự dưới đây là thứ tự ưu tiên. Không nên học sâu framework trước khi nắm được nền tảng ngôn ngữ, HTTP, database và tư duy lập trình.

#### Giai đoạn 0 — Nền tảng phát triển phần mềm

**Kiến thức cần học:**

- Hệ điều hành và đường dẫn file.
- Terminal / PowerShell và các lệnh cơ bản.
- Git: repository, commit, branch, merge, diff, revert.
- GitHub và quy trình làm việc với source code.
- Biến môi trường, file cấu hình và dependency.
- JSON, YAML và Markdown.
- Debugging: đọc lỗi, stack trace, log và tái hiện bug.

**Áp dụng vào dự án:**

- Quản lý lịch sử thay đổi.
- Phân biệt code source, file cấu hình và dữ liệu runtime.
- Tìm nguyên nhân lỗi khi frontend hoặc backend không khởi động.
- Tránh ghi API key, mật khẩu hoặc secret trực tiếp vào source code.

**Tiêu chí hoàn thành:**

- Tự tạo branch, commit và xem diff.
- Đọc được stack trace cơ bản.
- Biết cách cấu hình biến môi trường mà không đưa secret lên Git.

---

#### Giai đoạn 1 — Python cơ bản đến nâng cao

##### 1.1. Nền tảng bắt buộc

- Kiểu dữ liệu: `int`, `float`, `str`, `bool`, `None`.
- Collection: `list`, `tuple`, `set`, `dict`.
- Điều kiện và vòng lặp.
- Function, tham số, giá trị trả về và phạm vi biến.
- Comprehension.
- Module và package.
- Exception handling.
- Đọc/ghi file và JSON.
- Type hints.

**Áp dụng:** Xử lý dữ liệu nhân vật, kỹ năng, vũ khí, trang bị và hồ sơ người chơi.

##### 1.2. Lập trình hướng đối tượng (OOP)

Cần nắm:

- Class và object.
- Attribute và method.
- Constructor.
- Encapsulation.
- Inheritance.
- Polymorphism.
- Composition.
- Abstract class và interface thông qua `Protocol` hoặc `ABC`.

**Áp dụng:** Mô hình hóa Operator, Weapon, Skill, Equipment, Team và các adapter dữ liệu.

Không lạm dụng kế thừa. Ưu tiên composition khi các thành phần có thể kết hợp linh hoạt.

##### 1.3. Kiến thức nâng cao

- Iterator và generator.
- Decorator.
- Context manager.
- Dataclass.
- Enum.
- Async/await.
- Typing nâng cao.
- Logging.
- Unit testing với pytest.
- Quản lý dependency và virtual environment.

**Áp dụng:** Xây dựng service bất đồng bộ, xử lý dữ liệu lớn, kiểm thử thuật toán và quản lý lỗi.

##### Bài tập

1. Viết class `Operator` có ID, tên và thuộc tính cần thiết.
2. Viết hàm lọc Operator theo điều kiện.
3. Viết hàm tính điểm một đội hình từ dữ liệu giả lập.
4. Viết unit test cho các hàm tính điểm.
5. Tách logic thành module thay vì viết tất cả trong một file.

---

#### Giai đoạn 2 — TypeScript, JavaScript và React

##### 2.1. JavaScript cần nắm

- Biến, kiểu dữ liệu, toán tử.
- Function và arrow function.
- Object, array và destructuring.
- Scope và closure.
- Promise.
- `async/await`.
- Event loop ở mức khái niệm.
- ES Modules: `import` và `export`.
- Xử lý lỗi bất đồng bộ.

##### 2.2. TypeScript

- Type và interface.
- Union và intersection.
- Optional property.
- Generics.
- Type narrowing.
- Utility types.
- Enum hoặc string literal unions.
- Kiểu dữ liệu cho API request/response.

**Áp dụng:** Định nghĩa kiểu `Operator`, `Team`, `Build`, `Weapon` và dữ liệu trả về từ backend.

Không dùng `any` để né lỗi kiểu dữ liệu. Chỉ dùng khi có lý do rõ ràng và có biện pháp kiểm soát.

##### 2.3. React

- Component.
- Props và state.
- Event handling.
- Conditional rendering.
- List rendering và key.
- Hooks: `useState`, `useEffect`, `useMemo`, `useCallback`.
- Form và controlled component.
- Component composition.
- Tách logic và giao diện.
- Loading, error và empty states.

**Áp dụng:** Hiển thị danh sách nhân vật, bộ lọc, lựa chọn nhân vật, cấu hình đội hình và kết quả phân tích.

##### 2.4. Next.js

- App Router.
- Pages và layouts.
- Server Components và Client Components.
- Route handlers.
- Dynamic routes.
- Loading và error boundaries.
- Metadata.
- Data fetching và caching.
- Biến môi trường phía server và client.
- Tổ chức thư mục theo tính năng.

**Áp dụng:** Xây dựng dashboard, trang Operator, trang Team Builder, trang Build và Settings.

##### Bài tập

1. Tạo component hiển thị một Operator.
2. Tạo danh sách Operator có tìm kiếm và lọc.
3. Tạo form chọn thành viên cho một đội hình.
4. Gọi API backend và hiển thị loading/error.
5. Tách component lớn thành các component nhỏ có trách nhiệm rõ ràng.

---

#### Giai đoạn 3 — Web, HTTP và thiết kế API

**Kiến thức cần nắm:**

- Client–Server architecture.
- HTTP request và response.
- Method: GET, POST, PUT, PATCH, DELETE.
- Status code: 2xx, 3xx, 4xx, 5xx.
- Header, body, query parameter và path parameter.
- JSON serialization.
- REST API.
- CORS.
- Authentication và authorization.
- Cookie, session, token và API key.
- Pagination, filtering và sorting.
- Rate limiting.
- Idempotency.
- API versioning.
- OpenAPI / Swagger.

**Áp dụng:**

Frontend Next.js gửi request đến FastAPI. Backend xác thực dữ liệu, thực hiện nghiệp vụ, truy vấn database và trả response có cấu trúc.

Ví dụ minh họa — không phải endpoint chính thức của game:

```http
GET /api/v1/operators
Accept: application/json
```

Response minh họa:

```json
{
  "items": [],
  "total": 0
}
```

Endpoint nội bộ của ứng dụng phải được thiết kế và kiểm thử. Không được nhầm API nội bộ này với API chính thức của nhà phát hành game.

**Tiêu chí hoàn thành:**

- Tự giải thích một request đi qua những bước nào.
- Biết phân biệt lỗi validation, authentication, business logic và server.
- Đọc được tài liệu OpenAPI của backend.

---

#### Giai đoạn 4 — FastAPI và thiết kế Backend

**Kiến thức cần học:**

- ASGI và vai trò của server ứng dụng.
- FastAPI application.
- Router và dependency injection.
- Path/query/body parameters.
- Pydantic schema.
- Request validation và response model.
- Middleware.
- Exception handler.
- Async endpoint và khi nào không cần async.
- Background task.
- Logging.
- Cấu hình theo môi trường.
- OpenAPI documentation.

**Phân lớp Backend:**

| Thành phần | Trách nhiệm |
|---|---|
| API / Router | Nhận HTTP request và trả HTTP response |
| Schema | Kiểm tra, chuẩn hóa cấu trúc dữ liệu |
| Service | Xử lý nghiệp vụ |
| Repository | Truy cập dữ liệu |
| Model | Biểu diễn cấu trúc dữ liệu trong database |
| Integration / Adapter | Giao tiếp với nguồn dữ liệu bên ngoài |
| Core | Cấu hình và thành phần dùng chung |

**Luồng xử lý điển hình:**

```text
HTTP Request
    ↓
API Router
    ↓
Pydantic Validation
    ↓
Service
    ↓
Repository
    ↓
PostgreSQL
    ↓
Service
    ↓
Response Schema
    ↓
HTTP Response
```

**Lưu ý:** Không phải request nào cũng cần truy vấn database. Service có thể gọi thuật toán hoặc adapter tùy nghiệp vụ.

**Tiêu chí hoàn thành:**

- Tạo được router và endpoint.
- Viết schema request/response.
- Tách business logic khỏi router.
- Xử lý lỗi có cấu trúc.
- Viết test cho endpoint và service.

---

#### Giai đoạn 5 — Database và SQL

##### 5.1. SQL cơ bản

- Database, table, row, column.
- Primary key và foreign key.
- `SELECT`, `INSERT`, `UPDATE`, `DELETE`.
- `WHERE`, `ORDER BY`, `GROUP BY`.
- JOIN.
- Aggregate functions.
- Subquery.
- Index.
- Constraint.

##### 5.2. PostgreSQL

- Data types.
- UUID và identity.
- JSONB khi thực sự cần.
- Unique/check constraints.
- Foreign key behavior.
- Index strategy.
- Transaction.
- Isolation ở mức cơ bản.
- Query plan và `EXPLAIN`.

##### 5.3. Thiết kế dữ liệu

Cần hiểu:

- Entity và relationship.
- One-to-one, one-to-many, many-to-many.
- Normalization.
- Referential integrity.
- Lịch sử phiên bản dữ liệu.
- Dữ liệu nguồn và thời điểm đồng bộ.

##### Các nhóm dữ liệu dự kiến

- `game_versions`
- `operators`
- `operator_localizations`
- `operator_stats`
- `skills`
- `skill_effects`
- `weapons`
- `weapon_effects`
- `gear`
- `player_profiles`
- `player_operators`
- `data_sources`
- `sync_runs`

Đây là nhóm thực thể định hướng thiết kế, không phải cam kết rằng mọi bảng đã được triển khai. Schema thực tế phải được đối chiếu với migration và source code hiện hành.

**Tiêu chí hoàn thành:**

- Tự viết query JOIN.
- Giải thích quan hệ giữa các bảng.
- Biết vì sao cần index và khi nào index không có lợi.
- Phân biệt migration với chỉnh sửa trực tiếp database.

---

#### Giai đoạn 6 — SQLAlchemy 2 và Alembic

**SQLAlchemy 2:**

- Engine và connection.
- Session.
- Declarative mapping.
- ORM model.
- Relationship.
- Select statement.
- Transaction.
- Lazy/eager loading.
- N+1 query problem.
- Session lifecycle.

**Alembic:**

- Migration.
- Revision.
- Upgrade và downgrade.
- Autogenerate.
- Kiểm tra migration trước khi chạy.
- Xử lý thay đổi schema an toàn.

**Áp dụng:** Đồng bộ cấu trúc database với source code, quản lý thay đổi schema theo lịch sử và triển khai nhất quán giữa các môi trường.

**Tiêu chí hoàn thành:**

- Tạo model và migration.
- Chạy upgrade/downgrade trên database thử nghiệm.
- Kiểm tra migration có làm mất dữ liệu hay không.
- Viết truy vấn ORM có kiểm soát.

---

#### Giai đoạn 7 — Thuật toán xây dựng và đánh giá đội hình

Đây là phần logic cốt lõi của Team Builder. Cần học thuật toán trước khi dựa vào AI để giải thích kết quả.

**Kiến thức nền:**

- Toán rời rạc cơ bản.
- Tập hợp và quan hệ.
- Logic mệnh đề.
- Hàm và ánh xạ.
- Độ phức tạp thời gian/không gian.
- Big-O.
- Sorting và searching.
- Greedy.
- Backtracking.
- Combinatorics.
- Graph ở mức cơ bản.
- Multi-objective optimization.
- Constraint satisfaction.

**Thiết kế bài toán:**

1. Xác định dữ liệu đầu vào: Operator sở hữu, cấp độ, vũ khí, trang bị và các ràng buộc.
2. Xác định điều kiện hợp lệ của đội hình.
3. Xác định tiêu chí đánh giá.
4. Tạo hàm tính điểm có thể giải thích.
5. Sinh các đội hình ứng viên.
6. Loại đội hình vi phạm ràng buộc.
7. Xếp hạng theo tiêu chí đã định nghĩa.
8. Trả về điểm thành phần và lý do đánh giá.

**Các tiêu chí có thể nghiên cứu:**

- Synergy giữa các Operator.
- Vai trò và độ bao phủ vai trò.
- Khả năng đáp ứng điều kiện chiến đấu.
- Hiệu quả kỹ năng và hiệu ứng.
- Tương thích vũ khí/trang bị.
- Ràng buộc từ hồ sơ người chơi.

Chỉ đưa tiêu chí vào hệ thống khi có dữ liệu đáng tin cậy và quy tắc tính toán được định nghĩa rõ. Không tự bịa chỉ số hoặc cơ chế game.

**Đánh giá thuật toán:**

- Unit test cho từng quy tắc.
- Test các trường hợp biên.
- So sánh kết quả với bộ dữ liệu kiểm thử đã xác minh.
- Đo thời gian chạy.
- Kiểm tra tính ổn định và khả năng giải thích.
- Phân biệt “không tìm thấy đội hình” với “thiếu dữ liệu để kết luận”.

**Tiêu chí hoàn thành:**

Có thể giải thích vì sao một đội hình được xếp hạng cao hơn đội hình khác bằng các tiêu chí và điểm thành phần cụ thể.

---

#### Giai đoạn 8 — AI giải thích kết quả

**Kiến thức cần học:**

- Phân biệt AI tạo sinh với thuật toán xác định.
- Prompt design.
- Structured input/output.
- JSON schema và validation.
- Hallucination.
- Grounding.
- Context management.
- Token và giới hạn context.
- Đánh giá chất lượng đầu ra.
- Bảo vệ dữ liệu và secret.
- Chi phí, latency và fallback.

**Nguyên tắc Hybrid:**

```text
Dữ liệu đã xác minh
       ↓
Thuật toán tính toán
       ↓
Kết quả có cấu trúc + điểm thành phần
       ↓
AI nhận kết quả và ngữ cảnh được phép
       ↓
Giải thích bằng ngôn ngữ tự nhiên
```

AI không được tự quyết định chỉ số, tự tạo dữ liệu Operator hoặc thay đổi kết quả thuật toán. Nếu thiếu dữ liệu, AI phải nêu rõ giới hạn thay vì đoán.

**Tiêu chí hoàn thành:**

- Tách phần tính toán khỏi phần diễn giải.
- Kiểm tra cấu trúc đầu ra AI.
- Phát hiện nội dung không được hỗ trợ bởi dữ liệu đầu vào.
- Có phương án hiển thị kết quả thuật toán khi AI không khả dụng.

---

#### Giai đoạn 9 — Tích hợp nguồn dữ liệu chính thức

**Kiến thức cần học:**

- API documentation.
- Authentication theo cơ chế được nhà cung cấp công bố.
- HTTP client.
- Timeout và retry.
- Rate limit.
- Pagination.
- Data mapping.
- Data validation.
- Data provenance.
- Cache.
- Đồng bộ định kỳ.
- Versioning.
- Audit log.

**Quy tắc bắt buộc:**

- Chỉ tích hợp API chính thức và phương thức truy cập được cho phép.
- Không suy đoán endpoint hoặc schema chưa được tài liệu chính thức xác nhận.
- Không tự tạo token, cookie hoặc credential.
- Không vượt giới hạn truy cập.
- Khi chưa có API chính thức phù hợp, giữ adapter ở trạng thái chưa triển khai hoặc hỗ trợ nhập dữ liệu hợp lệ; phải công khai giới hạn.
- Ghi nhận nguồn, thời điểm lấy dữ liệu và phiên bản dữ liệu.
- Phân biệt dữ liệu thiếu, dữ liệu cũ và dữ liệu xác nhận không tồn tại.

**Tiêu chí hoàn thành:**

Có thể truy vết một trường dữ liệu trong ứng dụng về nguồn và thời điểm cập nhật của nó.

---

#### Giai đoạn 10 — Docker, kiểm thử và triển khai

**Docker:**

- Image và container.
- Dockerfile.
- Docker Compose.
- Volume.
- Network.
- Port mapping.
- Environment variables.
- Build cache.
- Health check.
- Persistent storage.

**Testing:**

- Unit test.
- Integration test.
- API test.
- Frontend component test.
- End-to-end test.
- Mock và fixture.
- Regression test.

**Chất lượng và bảo mật:**

- Lint và format.
- Type checking.
- Dependency audit.
- Secret management.
- Input validation.
- Least privilege.
- Logging không chứa secret.
- Backup và restore database.

**Triển khai:**

- Development / staging / production.
- Build và release.
- Migration khi deploy.
- Monitoring.
- Error tracking.
- Backup.
- Rollback.

**Tiêu chí hoàn thành:**

Có thể dựng môi trường từ cấu hình dự án, chạy test và triển khai mà không phụ thuộc vào thiết lập thủ công trên một máy duy nhất.

---

<a id="p1-4-kien-truc"></a>

### 4. Hiểu kiến trúc tổng thể của dự án

```text
┌──────────────────────────────────────┐
│            Next.js Frontend          │
│ Dashboard / Operators / Team Builder │
└──────────────────┬───────────────────┘
                   │ HTTP / JSON
                   ▼
┌──────────────────────────────────────┐
│             FastAPI Backend          │
│ Router → Schema → Service            │
│              │                       │
│       ┌──────┴────────┐               │
│       ▼               ▼               │
│ Repository       Team Analyzer        │
│       │          / Scoring Engine     │
│       ▼               │               │
│ PostgreSQL            ▼               │
│                 AI Explanation        │
│                                      │
│ Official Data Adapter (khi có API)    │
└──────────────────────────────────────┘
```

Sơ đồ thể hiện trách nhiệm logic, không khẳng định mọi thành phần đã được triển khai.

#### Trách nhiệm từng lớp

- **Frontend:** Hiển thị dữ liệu, nhận thao tác người dùng và trình bày kết quả.
- **API:** Cung cấp giao diện HTTP ổn định.
- **Schema:** Kiểm tra dữ liệu vào/ra.
- **Service:** Điều phối nghiệp vụ.
- **Repository:** Cô lập thao tác truy cập database.
- **Analyzer / Scoring Engine:** Tính toán và xếp hạng đội hình.
- **AI Explanation:** Diễn giải kết quả đã được tính toán.
- **Official Data Adapter:** Cô lập tích hợp nguồn dữ liệu chính thức.
- **Database:** Lưu dữ liệu game đã xác minh và dữ liệu hồ sơ người dùng.

#### Nguyên tắc phân tách

Không để component frontend tự tính toán nghiệp vụ phức tạp. Không để router chứa toàn bộ logic. Không để AI thay thế scoring engine. Không để logic phân tích phụ thuộc trực tiếp vào cách lấy dữ liệu từ một nguồn cụ thể.

---

<a id="p1-5-cach-hoc"></a>

### 5. Cách học khi thêm, sửa, xóa hoặc thay thế code

#### Khi thêm code

Phải hiểu:
- Chức năng mới giải quyết vấn đề gì?
- Input/output là gì?
- Module mới phụ thuộc vào đâu?
- Có thể tái sử dụng thành phần hiện có không?
- Test nào chứng minh chức năng hoạt động?

#### Khi sửa code

Phải hiểu:
- Hành vi cũ là gì?
- Hành vi mới là gì?
- Vì sao hành vi cũ không còn phù hợp?
- Có ảnh hưởng đến API contract, database hoặc frontend không?
- Có regression test không?

#### Khi xóa code

Phải hiểu:
- Thành phần đó đang được dùng ở đâu?
- Có dependency gián tiếp không?
- Có dữ liệu hoặc migration liên quan không?
- Xóa có làm mất khả năng tương thích không?
- Có cần migration hoặc hướng dẫn chuyển đổi không?

#### Khi thay thế code

Phải hiểu:
- Giải pháp cũ và mới khác nhau thế nào?
- Vì sao thay thế tốt hơn trong bối cảnh này?
- Chi phí chuyển đổi là gì?
- Có thay đổi interface hoặc hành vi không?
- Cần kiểm thử tương thích nào?

---

<a id="p1-6-checklist"></a>

### 6. Checklist tự đánh giá sau mỗi giai đoạn

- [ ] Tôi giải thích được vấn đề mà thay đổi giải quyết.
- [ ] Tôi hiểu các khái niệm nền tảng liên quan.
- [ ] Tôi đọc và giải thích được code mới.
- [ ] Tôi hiểu luồng dữ liệu và các dependency.
- [ ] Tôi biết lý do chọn cách triển khai.
- [ ] Tôi hiểu lợi ích và đánh đổi.
- [ ] Tôi tự chạy được test liên quan.
- [ ] Tôi có thể tự sửa một lỗi nhỏ trong phần vừa học.
- [ ] Tôi không phụ thuộc vào việc AI giải thích lại toàn bộ code.

---

<a id="p1-7-cap-nhat"></a>

### 7. Quy định cập nhật tài liệu học tập

- **[docs/quy_tac.md](quy_tac.md) (Phần I):** Là tài liệu khung kiến thức và lộ trình dài hạn, không phải nhật ký commit. Chỉ cập nhật khi:
  - Xuất hiện kiến thức hoặc công nghệ mới trong dự án.
  - Kiến trúc hoặc nguyên tắc kỹ thuật thay đổi.
  - Một phần kiến thức cần được giải thích lại để chính xác hơn.
  - Có bài học quan trọng từ lỗi hoặc quyết định kỹ thuật.
  - Có nội dung học mới cần bổ sung vào lộ trình.
- **[docs/learn.md](learn.md):** Là tài liệu kiến thức kỹ thuật chi tiết cần nắm chắc của dự án:
  - **Bắt buộc cập nhật khi code thay đổi** (thêm mới, sửa đổi, tái cấu trúc hoặc thay thế mã nguồn, cấu hình chạy, database, API, test): bổ sung giải thích chi tiết các kiến thức kỹ thuật mới/liên quan **kèm phần so sánh rõ cái cũ và cái mới** (cơ chế cũ là gì, cơ chế mới là gì, khác nhau ở điểm cốt lõi nào, vì sao đổi, lợi ích và đánh đổi).
  - Viết theo dạng tài liệu học trực tiếp có ví dụ từ code thật và lỗi thường gặp; không viết kiểu tóm tắt commit hay liệt kê tên khái niệm mà thiếu giải thích.
  - Không cần cập nhật khi chỉ chỉnh sửa file tài liệu (`.md`) mà không thay đổi code.
- Không chép toàn bộ danh sách file thay đổi vào tài liệu học tập. Chi tiết thêm/sửa/xóa/thay thế phải ghi trong [docs/update.md](update.md).

---

<a id="p1-8-tieu-chuan"></a>

### 8. Tiêu chuẩn hoàn thành dự án về mặt kiến thức

Người phát triển được xem là làm chủ dự án ở mức cơ bản đến trung cấp khi có thể:

1. Tự dựng môi trường và chạy toàn bộ ứng dụng.
2. Tự thêm một endpoint FastAPI có schema, service và test.
3. Tự tạo một trang Next.js lấy dữ liệu từ backend.
4. Tự thiết kế một bảng dữ liệu và migration phù hợp.
5. Tự viết và kiểm thử một quy tắc đánh giá đội hình.
6. Giải thích ranh giới giữa thuật toán và AI.
7. Truy vết nguồn gốc dữ liệu.
8. Đọc diff và đánh giá tác động của một thay đổi.

Mức nâng cao yêu cầu thêm khả năng tối ưu truy vấn, đánh giá thuật toán, xử lý đồng bộ dữ liệu đáng tin cậy, bảo mật, quan sát hệ thống và triển khai có rollback.

**Nguyên tắc cuối cùng (Phần I):** Mục tiêu không phải là hoàn thành code nhanh nhất, mà là xây dựng được một sản phẩm có thể giải thích, kiểm thử, bảo trì và mở rộng — đồng thời người phát triển hiểu được những gì mình đang xây dựng.

---

<a id="phan-2-nhat-ky"></a>

## PHẦN II. QUY CHUẨN NHẬT KÝ THAY ĐỔI MÃ NGUỒN

> **Mục đích:** Quy định cách ghi lại đầy đủ, chính xác và có thể truy vết mọi thay đổi trong source code, cấu hình chạy, database, API và test. Lịch sử cập nhật thực tế được ghi tại [docs/update.md](update.md).

<a id="p2-1-quy-dinh"></a>

### 1. Quy định sử dụng

Nhật ký thay đổi ([docs/update.md](update.md)) là nhật ký thay đổi kỹ thuật, không phải tài liệu dạy kiến thức.

Chỉ bắt buộc ghi nhận khi có thay đổi **code** (mã nguồn, cấu hình chạy, database/migration, API, test). Thay đổi riêng trên các file tài liệu (`.md`) không nhất thiết phải ghi nhật ký trừ khi người phụ trách yêu cầu riêng.

Mọi thay đổi code được đưa vào nhánh chính hoặc được xem là một phần của dự án phải được ghi nhận, bao gồm:

- **ADD — Thêm mới:** File, module, function, class, component, endpoint, bảng, trường dữ liệu, dependency hoặc chức năng mới.
- **MODIFY — Chỉnh sửa:** Thay đổi logic, cấu trúc, giao diện, cấu hình, kiểu dữ liệu hoặc hành vi hiện có.
- **DELETE — Xóa:** Loại bỏ file, function, class, component, endpoint, bảng, trường dữ liệu hoặc dependency.
- **REPLACE — Thay thế:** Dùng cách triển khai mới thay cho cách cũ; phải nêu rõ phần bị thay thế và phần thay thế.
- **MOVE/RENAME — Di chuyển/đổi tên:** Thay đổi đường dẫn hoặc tên mà không nhất thiết thay đổi hành vi.
- **FIX — Sửa lỗi:** Khắc phục lỗi đã xác định.
- **REFACTOR — Tái cấu trúc:** Cải thiện cấu trúc nội bộ mà không chủ đích thay đổi hành vi bên ngoài.
- **CONFIG — Cấu hình:** Thay đổi môi trường, Docker, dependency hoặc thiết lập triển khai.

Một thay đổi có thể mang nhiều nhãn. Không được dùng từ “cập nhật” chung chung để thay thế mô tả cụ thể.

---

<a id="p2-2-nguyen-tac"></a>

### 2. Nguyên tắc ghi nhật ký

1. Ghi sau khi đã xác định chính xác diff, không ghi theo dự định chưa thực hiện.
2. Không ghi file là đã thêm, xóa hoặc sửa nếu thay đổi đó chưa xảy ra.
3. Không tuyên bố test thành công nếu chưa chạy test và quan sát kết quả.
4. Nêu rõ đường dẫn file và thành phần bị ảnh hưởng.
5. Phân biệt thay đổi code với thay đổi dữ liệu hoặc migration.
6. Nếu một thay đổi ảnh hưởng API contract, database schema hoặc biến môi trường, phải ghi riêng tác động đó.
7. Nếu thay đổi bị hoàn tác, ghi một mục mới tham chiếu thay đổi trước; không xóa lịch sử cũ.
8. Không ghi secret, token, mật khẩu hoặc thông tin nhạy cảm vào nhật ký.
9. Mỗi mục phải có ngày, mã phiên bản hoặc commit nếu có.
10. Những thay đổi chưa được xác minh phải ghi rõ trạng thái **Chưa xác minh**.

---

<a id="p2-3-mau"></a>

### 3. Mẫu ghi nhận một lần cập nhật

Sao chép mẫu sau cho mỗi lần cập nhật vào [docs/update.md](update.md) (mới nhất lên trên):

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
| MODIFY | `path/to/file` | Hành vi cũ | Hành vi mới |
| DELETE | `path/to/file` | Thành phần bị xóa | Không còn |
| REPLACE | `path/to/file` | Cách triển khai cũ | Cách triển khai mới |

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
- `path/to/another-file`

### 5. Kiểm thử và xác minh
- Lệnh hoặc thao tác đã chạy:
- Kết quả thực tế:
- Test pass/fail:
- Nội dung chưa kiểm chứng:

### 6. Rủi ro và lưu ý
Các rủi ro, giới hạn, yêu cầu migration hoặc thao tác cần thiết.

### 7. Tài liệu học liên quan
Tham chiếu giai đoạn tương ứng trong `docs/quy_tac.md` (ví dụ: `docs/quy_tac.md — Giai đoạn 4: FastAPI`) và bài kiến thức trong `docs/learn.md` (nếu có).

### 8. Việc còn lại
- [ ] Công việc chưa hoàn thành
```

---

<a id="p2-4-loai-thay-doi"></a>

### 4. Quy tắc ghi theo từng loại thay đổi

#### 4.1. ADD — Thêm mới

Phải ghi:
- Tên file hoặc thành phần mới.
- Trách nhiệm của nó.
- Input/output hoặc interface.
- Dependency mới.
- Cách thành phần kết nối với kiến trúc hiện tại.
- Test mới tương ứng.

Ví dụ mô tả đúng:

> ADD `backend/app/services/team_scoring.py`: tạo service tính điểm đội hình từ dữ liệu đã được xác minh. Service nhận danh sách Operator và các tiêu chí đánh giá, trả về điểm thành phần cùng kết quả xếp hạng.

Không ghi “thêm file tính điểm” vì không cho biết file làm gì.

#### 4.2. MODIFY — Chỉnh sửa

Phải ghi:
- Hành vi trước.
- Hành vi sau.
- Lý do chỉnh sửa.
- Ảnh hưởng đến nơi đang sử dụng thành phần đó.
- Test hồi quy cần chạy.

#### 4.3. DELETE — Xóa

Phải ghi:
- Thành phần bị xóa.
- Lý do xóa.
- Nơi sử dụng đã được xử lý như thế nào.
- Có ảnh hưởng database, API hoặc dữ liệu người dùng không.
- Có cần migration hoặc hướng dẫn chuyển đổi không.

Không xóa lịch sử thay đổi cũ khỏi nhật ký.

#### 4.4. REPLACE — Thay thế

Phải ghi rõ hai phía:

| Nội dung | Mô tả |
|---|---|
| Cách cũ | Thành phần hoặc phương pháp trước khi thay |
| Cách mới | Thành phần hoặc phương pháp được dùng thay |
| Lý do | Vấn đề của cách cũ |
| Lợi ích | Cải thiện cụ thể |
| Đánh đổi | Chi phí hoặc giới hạn mới |
| Tương thích | Những nơi cần sửa theo |
| Xác minh | Test chứng minh thay thế thành công |

Không ghi REPLACE nếu thực tế chỉ bổ sung một nhánh xử lý mới.

#### 4.5. FIX — Sửa lỗi

Phải ghi:
- Biểu hiện lỗi.
- Điều kiện tái hiện.
- Nguyên nhân gốc (nếu đã xác định).
- Cách sửa.
- Test tái hiện lỗi trước đây và xác nhận đã hết lỗi.

#### 4.6. REFACTOR — Tái cấu trúc

Phải ghi:
- Cấu trúc trước và sau.
- Lý do tái cấu trúc.
- Xác nhận hành vi bên ngoài có thay đổi hay không.
- Test hồi quy.
- Lợi ích về khả năng bảo trì hoặc mở rộng.

---

<a id="p2-5-database"></a>

### 5. Quy định riêng cho thay đổi Database

Khi thêm, sửa, xóa hoặc thay thế schema, phải ghi:

- Tên bảng và cột bị ảnh hưởng.
- Kiểu dữ liệu cũ và mới.
- Primary key, foreign key, unique/check constraint có thay đổi không.
- Index được thêm hoặc xóa.
- Tên migration/revision.
- Hành vi `upgrade` và `downgrade`.
- Ảnh hưởng đến dữ liệu hiện có.
- Backup hoặc kế hoạch chuyển đổi nếu cần.

Không coi việc sửa ORM model là đã hoàn thành thay đổi database. Phải kiểm tra migration tương ứng và trạng thái database thực tế.

---

<a id="p2-6-api"></a>

### 6. Quy định riêng cho API

Khi thêm hoặc thay đổi endpoint, ghi:

- HTTP method và route.
- Request schema.
- Response schema.
- Status code quan trọng.
- Authentication/authorization nếu có.
- Validation và error response.
- Endpoint hoặc client nào bị ảnh hưởng.
- Tài liệu OpenAPI và test liên quan.

Phải phân biệt API nội bộ của ứng dụng với API chính thức của nhà phát hành game.

---

<a id="p2-7-thuat-toan-ai"></a>

### 7. Quy định riêng cho thuật toán và AI

#### Thuật toán

Ghi:
- Quy tắc hoặc tiêu chí được thêm/sửa/xóa.
- Input và output.
- Công thức hoặc cách đánh giá thay đổi.
- Độ phức tạp nếu thay đổi đáng kể.
- Bộ test và trường hợp biên.
- Tác động đến thứ hạng đội hình.

#### AI giải thích

Ghi:
- Prompt hoặc cấu trúc input thay đổi.
- Schema output thay đổi.
- Quy tắc grounding/validation thay đổi.
- Cơ chế xử lý khi AI lỗi hoặc trả dữ liệu không hợp lệ.
- Ảnh hưởng đến chi phí, độ trễ hoặc chất lượng nếu đã đo.

AI chỉ diễn giải kết quả có căn cứ. Không ghi thay đổi theo cách khiến AI trở thành nguồn tự quyết định chỉ số hoặc dữ liệu game.

---

<a id="p2-8-du-lieu"></a>

### 8. Quy định riêng cho nguồn dữ liệu chính thức

Mỗi thay đổi tích hợp phải ghi:

- Tên nguồn và tài liệu chính thức tham chiếu.
- Endpoint hoặc phương thức được tài liệu xác nhận (nếu có).
- Cơ chế xác thực được cấp phép.
- Trường dữ liệu lấy được.
- Thời điểm đồng bộ.
- Rate limit, timeout và retry.
- Cách lưu nguồn gốc dữ liệu.
- Trạng thái: Đã xác minh / Chưa xác minh / Chưa triển khai.

Không ghi một endpoint giả định như thể đó là API chính thức. Khi chưa có tài liệu xác nhận, ghi rõ adapter chưa được kết nối.

---

<a id="p2-9-anh-huong"></a>

### 9. Phân loại mức độ ảnh hưởng

| Mức | Ý nghĩa | Ví dụ |
|---|---|---|
| LOW | Thay đổi cục bộ, ít ảnh hưởng | Sửa nội dung hiển thị |
| MEDIUM | Ảnh hưởng một module hoặc luồng chức năng | Thêm bộ lọc Operator |
| HIGH | Ảnh hưởng nhiều module hoặc contract | Thay đổi response API |
| CRITICAL | Có nguy cơ mất dữ liệu, lộ secret hoặc gián đoạn hệ thống | Migration phá hủy dữ liệu, thay đổi cơ chế xác thực |

Mỗi mục cập nhật nên có dòng:

`**Mức độ ảnh hưởng:** LOW / MEDIUM / HIGH / CRITICAL`

---

<a id="p2-10-trang-thai"></a>

### 10. Tổng quan trạng thái dự án

Cập nhật bảng này khi có thay đổi trạng thái đáng kể. Không đánh dấu hoàn thành chỉ vì đã tạo file hoặc viết code.

| Hạng mục | Trạng thái | Ghi chú |
|---|---|---|
| Frontend Next.js | Đã xác minh (2026-12-21) | `npm ci`, `8/8` test Node (`api.test.mjs`), `npm run lint`, `npm run build` và render sống HTTP 200 trên `127.0.0.1:3000` đều đạt trên thư mục clone sạch |
| Backend FastAPI | Đã xác minh (2026-12-21) | 15/15 test API, 6/6 test unit và 6/6 test tích hợp DB đạt (Health 200/503 tự phục hồi trên PostgreSQL thật, hợp đồng lỗi 1.6) |
| PostgreSQL schema | Đã xác minh baseline (2026-12-21) | `alembic upgrade head` đạt revision gốc `3d165599b720`; chưa có bảng nghiệp vụ Phase 2 |
| SQLAlchemy / Alembic | Đã xác minh (2026-12-21) | `test_database.py` (vòng đời session) và `test_migrations.py` (upgrade/downgrade/upgrade trên schema cô lập) đạt |
| Team scoring engine | Chưa xác minh | Chưa triển khai (thuộc Phase 4) |
| AI explanation | Chưa xác minh | Chưa triển khai (thuộc Phase 6) |
| Official data adapter | Đã chốt D1 (2026-12-21): chưa triển khai có chủ đích | MVP dùng dữ liệu mẫu (`is_sample = true`); nguồn chính thức chỉ đối chiếu, không nhập catalog thật hay đồng bộ tài khoản và không giả định endpoint |
| Docker | Đã xác minh (2026-12-21) | PostgreSQL 17 `healthy` trên `127.0.0.1:5432`, giữ dữ liệu qua `down`/`up` với volume `pgdata` và xóa sạch bằng `down -v` |
| Automated tests | Đạt (2026-12-21) | Backend: `27/27` đạt (6 unit + 15 API + 6 tích hợp DB, 0 lỗi, 0 bỏ qua); Frontend Node: `8/8` đạt |

---

<a id="p2-11-lich-su"></a>

### 11. Ghi chú về lịch sử cập nhật

> Chỉ ghi các mục đã thực sự xảy ra vào [docs/update.md](update.md). Không tự tạo lịch sử giả định.

#### [Khởi tạo quy chuẩn] — Hợp nhất tài liệu học tập và quy chuẩn theo dõi thay đổi

- **Trạng thái:** Hoàn thành
- **Loại thay đổi:** ADD / DOCS
- **Phạm vi:** Tài liệu dự án
- **File:** `docs/quy_tac.md` (gộp từ `learn.md` và `update.md`)
- **Nội dung:** Hợp nhất quy chuẩn học tập (lộ trình 10 giai đoạn, quy tắc làm việc với AI, mẫu phân tích thay đổi) và quy chuẩn nhật ký thay đổi mã nguồn thành một tài liệu chuẩn; tách phần ghi chép thực tế sang [docs/learn.md](learn.md) và [docs/update.md](update.md).
- **Lưu ý:** Việc thiết lập tài liệu quy chuẩn không đồng nghĩa các chức năng frontend, backend, database hoặc AI đã được triển khai.

---

<a id="p2-12-checklist"></a>

### 12. Checklist trước khi kết thúc một lần cập nhật

- [ ] Đã xem diff thực tế.
- [ ] Đã phân loại ADD / MODIFY / DELETE / REPLACE / FIX / REFACTOR / CONFIG.
- [ ] Đã ghi đúng đường dẫn file.
- [ ] Đã mô tả nội dung trước và sau.
- [ ] Đã nêu lý do thay đổi.
- [ ] Đã đánh giá tác động đến frontend, backend, API, database và dữ liệu.
- [ ] Đã kiểm tra migration nếu có thay đổi database.
- [ ] Đã chạy test liên quan hoặc ghi rõ chưa chạy.
- [ ] Đã ghi rủi ro và việc còn lại.
- [ ] Đã tham chiếu kiến thức tương ứng trong `docs/quy_tac.md`; khi có thay đổi code, đã bổ sung kiến thức chi tiết kèm so sánh cái cũ và cái mới vào `docs/learn.md`.
- [ ] Không ghi secret hoặc thông tin xác thực.

---

**Nguyên tắc cuối cùng (Phần II):** Nhật ký thay đổi ([docs/update.md](update.md)) phải trả lời được ba câu hỏi: *Đã thay đổi chính xác điều gì? Vì sao thay đổi? Thay đổi đó ảnh hưởng đến những phần nào của hệ thống?*
