# Arknights: Endfield AI Team Builder

**Đặc tả và kế hoạch đồ án v3.0** · [Backlog theo giai đoạn](#backlog) · [Nhật ký học tập](update.md)

Ứng dụng web trên PC giúp người chơi chọn đội hình từ những nhân vật mình sở hữu. Người chơi chọn mục tiêu, đặt ràng buộc và xem các đội có điểm cao nhất, kèm vai trò từng thành viên, tương tác kỹ năng, điểm yếu và căn cứ tính điểm.

**Quyết định về dữ liệu.** Hai tài liệu nguồn chưa xác nhận có API công khai dành cho bên thứ ba. MVP dùng dữ liệu nhập từ file có nguồn hợp lệ và danh sách nhân vật do người chơi tự khai báo. Có thể phát triển và kiểm thử bằng dữ liệu mẫu được ghi nhãn rõ ràng.

## Mục lục

1. [Phạm vi và yêu cầu](#pham-vi)
2. [Nguồn và quy trình nhập dữ liệu](#du-lieu)
3. [Kiến trúc và mã nguồn](#kien-truc)
4. [Mô hình dữ liệu](#mo-hinh)
5. [Phân tích và xếp hạng đội hình](#thuat-toan)
6. [Hợp đồng API](#api)
7. [Kiểm thử và đánh giá](#kiem-thu)
8. [Rủi ro và bảo mật](#bao-mat)
9. [Kế hoạch 12 tuần](#ke-hoach) · [100 đầu việc](#backlog) · [Quyết định cần chốt](#quyet-dinh)
10. [Nghiệm thu và bảo vệ](#nghiem-thu)
11. [Phụ lục](#phu-luc)

<a id="pham-vi"></a>

## 1. Phạm vi và yêu cầu

Người mới cần biết nên dùng ai và đội còn thiếu vai trò nào. Người chơi lâu năm cần so sánh các phương án khi thay đổi mục tiêu hoặc ràng buộc. Quản trị viên cần nhập dữ liệu an toàn. Hội đồng có thể kiểm tra cách hệ thống tính điểm và tái lập kết quả.

### 1.1 Chức năng và tình huống sử dụng

**MVP** là phạm vi bắt buộc. **Nâng cao** là phần mở rộng. **Cần xác minh** đánh dấu giả định chưa đủ căn cứ để dùng như dữ kiện game. Mã FR và US giữ nguyên theo kế hoạch v2.0.

| Yêu cầu | Tình huống | Kết quả người dùng nhận được | Phạm vi |
|---|---|---|---|
| FR-01 | US-01, US-02 | Tìm kiếm theo tên hoặc mã, lọc theo độ hiếm, nguyên tố, nghề và loại vũ khí, phân trang, xem chi tiết và chỉ số | MVP |
| FR-02 | US-02 | Xem kỹ năng, hiệu ứng, điều kiện kích hoạt và dữ liệu vũ khí, trang bị liên quan nếu có | MVP |
| FR-03 | US-03 | Xem, thêm, sửa, xóa nhân vật trong danh sách sở hữu (roster) của từng hồ sơ | MVP |
| FR-04 | US-04 | Chọn mục tiêu và nhân vật bắt buộc hoặc loại trừ, nhận tối đa K đội hợp lệ có điểm cao nhất (Top-K) | MVP |
| FR-05 | US-06 | Phân tích một đội tự chọn bằng cùng quy tắc chấm điểm với chức năng đề xuất | MVP |
| FR-06 | US-05 | Xem điểm thành phần, vai trò, tương tác, điểm yếu và lý do theo mẫu | MVP, diễn giải bằng LLM là nâng cao |
| FR-07 | US-08 | Quản trị viên nhập theo lô, kiểm tra dữ liệu, xem lịch sử và khôi phục trạng thái cũ nếu lô lỗi | MVP |
| FR-08 | US-07 | Xem nguồn, phiên bản, thời điểm cập nhật và cảnh báo dữ liệu mẫu hoặc thiếu | MVP |
| FR-09 | US-09 | Nhận đề xuất vũ khí và trang bị theo vai trò | Nâng cao |
| FR-10 | US-09 | Xem thứ tự kỹ năng khả thi cùng điều kiện và xung đột | Nâng cao |

**Ngoài phạm vi** gồm ứng dụng di động, mô phỏng chính xác engine chiến đấu, dự đoán sát thương thực tế và mọi thao tác trực tiếp với game. Các giới hạn tích hợp nằm ở [mục 8](#bao-mat).

### 1.2 Yêu cầu phi chức năng

Các ngưỡng dưới đây là mục tiêu nghiệm thu. Chỉ công bố kết quả thực tế sau khi đo.

| Mã | Tiêu chí | Cách xác nhận |
|---|---|---|
| NFR-01 | API đọc có p95 < 300 ms với tối đa 500 nhân vật | Kiểm thử tải danh sách và chi tiết |
| NFR-02 | Đề xuất Top-K trong < 3 giây với tối đa 40 nhân vật, đội 4 người, không tính LLM | Đo theo kích thước roster, ghi K và cấu hình máy |
| NFR-03 | Cùng đầu vào, phiên bản và trọng số cho cùng điểm và thứ tự | Lặp 100 lần, gồm cả trường hợp bằng điểm |
| NFR-04 | Độ phủ dòng lệnh ≥ 90% cho thuật toán và ≥ 75% cho toàn backend | Báo cáo coverage |
| NFR-05 | Bảo vệ bí mật, kiểm tra đầu vào và giới hạn CORS | Rà soát cấu hình, API và log |
| NFR-06 | Nhập dữ liệu trọn lô hoặc hủy toàn bộ thay đổi | Gây lỗi giữa lô, đối chiếu dữ liệu trước và sau |
| NFR-07 | Truy được nguồn và phiên bản dữ liệu game, giải thích được từng điểm | Kiểm tra liên kết dữ liệu và kết quả API |
| NFR-08 | Khởi động DB bằng `docker compose up`, dựng môi trường theo README trong < 15 phút | Cài thử trên môi trường sạch |
| NFR-09 | Tắt LLM vẫn dùng được toàn bộ MVP | Khi bật LLM, kiểm tra timeout, giới hạn thử lại và phương án dự phòng |

<a id="du-lieu"></a>

## 2. Nguồn và quy trình nhập dữ liệu

### 2.1 Xác minh trước khi sử dụng

Ưu tiên tài liệu hoặc API chính thức, tiếp đến là tích hợp được phép có sự đồng ý của người chơi, thông tin công khai chính thức và dữ liệu tự biên soạn có dẫn nguồn. Sự tồn tại của Game Tools chưa đủ để kết luận bên thứ ba có quyền truy cập API.

Ghi kết quả vào `docs/data-source.md` theo mẫu sau. Phân biệt quyền đọc công khai với quyền tái sử dụng dữ liệu.

| Tên, URL | Ngày kiểm tra | Loại nguồn | Tài liệu developer | Điều khoản liên quan | Phạm vi | Quyết định và lý do |
|---|---|---|---|---|---|---|
| Điền theo nguồn | YYYY-MM-DD | Chính thức / cộng đồng / thủ công | Có / chưa tìm thấy | Trích dẫn và liên kết | Catalog / roster | Dùng / chờ / loại |

Kết luận riêng cho từng nhóm dữ liệu đã xác minh và còn thiếu. Khi chưa có phương thức tích hợp được phép, chỉ định nghĩa interface cho adapter chính thức, để phần gọi thật ở trạng thái `NotImplemented` và kiểm thử bằng mock.

### 2.2 Dữ liệu mẫu và dữ liệu thật

- Khởi đầu với 8–12 nhân vật giả lập như `Sample Operator 01`, đủ vai trò, hiệu ứng tương tác và trường hợp xung đột.
- Đặt `game_versions.is_sample = true` cho phiên bản mẫu. Không trộn dữ liệu mẫu và thật trong cùng phiên bản. Hiển thị cảnh báo trên giao diện và trả `is_sample_data` theo phiên bản đang dùng.
- Chỉ nhập thông tin nhân vật thật khi có căn cứ. Thiếu hiệu ứng thì ghi cảnh báo và chỉ tính phần có dữ liệu.
- Catalog là danh mục chung. Mỗi hồ sơ có roster riêng. Việc thêm nhân vật vào catalog không tự động thay đổi roster.

### 2.3 Nhập theo lô

1. Tạo bản ghi theo dõi lô với nguồn, phiên bản và thời điểm bắt đầu.
2. Kiểm tra trường bắt buộc, kiểu, khóa trùng, tham chiếu và cờ mẫu. Chuẩn hóa các giá trị hợp lệ.
3. Ghi toàn bộ dữ liệu game của lô trong một giao dịch. Khi game cập nhật, thêm phiên bản mới và giữ lịch sử cũ.
4. Nếu thành công, xác nhận giao dịch và ghi số bản ghi đã đọc, đã ghi cùng thời điểm kết thúc. Nếu lỗi, hoàn tác thay đổi và lưu nhật ký thất bại ngoài giao dịch vừa hủy.

<a id="kien-truc"></a>

## 3. Kiến trúc và mã nguồn

```mermaid
flowchart LR
    U[Người chơi] --> FE[Next.js] --> API[FastAPI] --> S[Services]
    S --> R[Repositories] --> DB[(PostgreSQL)]
    S --> A[Chấm điểm và xếp hạng]
    A --> E[Giải thích theo mẫu]
    E --> L[LLM tùy chọn và kiểm tra đầu ra]
    F[File nhập] --> I[Import service]
    D[Nguồn được phép] -.-> O[Official adapter] -.-> I
    I --> V[Kiểm tra và chuẩn hóa] --> R
```

Route nhận yêu cầu, gọi service và trả phản hồi. Service điều phối nghiệp vụ, repository truy cập dữ liệu. Thuật toán là hàm thuần nhận dữ liệu đã chuẩn hóa, không phụ thuộc SQLAlchemy, mạng hay LLM.

### 3.1 Lựa chọn công nghệ

| Thành phần | Công nghệ và lý do | Đánh đổi |
|---|---|---|
| Giao diện | Next.js, TypeScript, Tailwind CSS hỗ trợ nhiều trang, kiểu dữ liệu và giao diện nhất quán | Cần phân định rõ phần chạy trên server và trình duyệt so với Vite + React |
| Truy vấn | TanStack Query quản lý cache, tải và lỗi | Cần làm mới cache khi roster hoặc phiên bản thay đổi |
| API | FastAPI, Pydantic sinh OpenAPI tại `/docs` và kiểm tra dữ liệu trong Python | Cần tự xây phần quản trị nếu cần tính năng tương tự Django Admin |
| Lưu trữ | PostgreSQL kết hợp khóa ngoại với JSONB cho hiệu ứng linh hoạt | Cần schema kiểm tra phần JSONB |
| Truy cập DB | SQLAlchemy 2.0 và Alembic quản lý ORM và lịch sử migration | Cần kiểm thử cả nâng và hạ phiên bản |
| Tích hợp | HTTPX gọi nguồn được phép | Phải xử lý timeout và lỗi nguồn ngoài |
| Môi trường và kiểm thử | Docker Compose, Pytest, tùy chọn Vitest và Playwright | Kiểm thử tích hợp cần môi trường DB tái lập được |

### 3.2 Cấu trúc monorepo dự kiến

```text
arknights-endfield-ai-builder/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── app/                 # Trang chủ, operators, roster, teams, builds, settings
│   │   ├── components/          # Layout và thành phần theo chức năng
│   │   ├── lib/                 # API client và tiện ích
│   │   └── types/
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/                # Cấu hình, kết nối DB, logging
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── repositories/
│   │   ├── services/
│   │   ├── algorithms/          # roles, synergy, team_scoring, optimizer
│   │   ├── explanation/         # templates, llm_client, validator
│   │   ├── integrations/official/
│   │   ├── importers/
│   │   └── api/v1/
│   ├── alembic/
│   ├── alembic.ini
│   ├── config/
│   │   ├── goals.yaml           # Vai trò, hiệu ứng ưu tiên và quy tắc phạt
│   │   └── weights.yaml         # Trọng số chấm điểm
│   ├── tests/                   # unit, integration, api, fixtures
│   └── requirements.txt
├── data/seed/
├── docs/                        # Kiến trúc, schema, nguồn, kế hoạch, đánh giá, lộ trình học
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

<a id="mo-hinh"></a>

## 4. Mô hình dữ liệu

### 4.1 Danh tính và dữ liệu theo phiên bản

`operators` lưu danh tính ổn định của nhân vật. Roster tham chiếu danh tính này qua `player_operators.operator_id`. Mỗi bản cập nhật thêm dữ liệu vào `operator_versions`, giữ nguyên lịch sử và các giá trị `level`, `status` của người chơi.

Dùng `id` kiểu UUID làm khóa chính nội bộ. Bảng dữ liệu game theo phiên bản lưu `game_version_id`, `data_source_id` và `created_at`. Cột `external_id` của `operators` là duy nhất toàn cục. Cột `external_id` của `skills`, `weapons` và `gear_sets` là duy nhất trong phạm vi một phiên bản.

| Bảng | Cột nghiệp vụ chính |
|---|---|
| `game_versions` | `version_code, release_date, status, is_sample, created_at` |
| `data_sources` | `name, kind, url, terms_note, verified_at` |
| `sync_runs` | `data_source_id, game_version_id, started_at, finished_at, status, records_read, records_written, error_summary` |
| `operators` | `external_id, first_seen_version_id, created_at` |
| `operator_versions` | `operator_id, game_version_id, data_source_id, rarity, element, profession, weapon_type, availability` |
| `operator_localizations` | `operator_version_id, locale, name, description` |
| `operator_stats` | `operator_version_id, level, hp, atk, def, extra` |
| `skills` | `operator_version_id, external_id, skill_type, cost, cooldown, description_key` |
| `skill_effects` | `skill_id, effect_type, parameters, conditions, provides, requires` |
| `weapons` | `external_id, name, weapon_type, rarity, stats` |
| `weapon_effects` | `weapon_id, effect_type, parameters, conditions` |
| `gear_sets` | `external_id, name, set_bonus` |
| `gear_items` | `gear_set_id, slot, stats, effects` |
| `player_profiles` | `display_name, created_at` |
| `player_operators` | `player_profile_id, operator_id, level, status` |

Dùng JSONB cho tham số, điều kiện, chỉ số mở rộng và hiệu ứng linh hoạt. Dùng `text[]` cho `provides` và `requires`. Cờ mẫu được kế thừa từ `game_versions` theo mục 2.2. Vũ khí và bộ trang bị gắn trực tiếp với phiên bản vì roster chưa quản lý kho đồ. Nếu bổ sung kho cá nhân, có thể tách danh tính trang bị tương tự nhân vật.

### 4.2 Chọn phiên bản dữ liệu

Các API đọc catalog, `recommend` và `analyze` nhận `game_version` tùy chọn. Nếu bỏ qua, dùng phiên bản mặc định trong cấu hình, ưu tiên phiên bản đang hoạt động có `is_sample = false`.

1. Xác định phiên bản `V` một lần cho toàn bộ yêu cầu. Chỉ đọc thuộc tính, kỹ năng và hiệu ứng thuộc `V`.
2. Khi phân tích, nối roster với `operator_versions` bằng `LEFT JOIN` theo `(operator_id, V)` để phát hiện cả nhân vật thiếu dữ liệu phiên bản.
3. Chỉ dùng nhân vật có `availability = active`. Với mỗi nhân vật có trạng thái `removed` hoặc thiếu dòng ở `V`, loại khỏi tập khả dụng và thêm tên nhân vật cùng phiên bản vào `warnings`. Nếu thiếu tên, dùng mã `external_id` để nhận diện. Giữ nguyên roster.
4. Trả `data_version` tương ứng với `V`. Nếu nhân vật không khả dụng nằm trong danh sách bắt buộc hoặc đội tự chọn, báo rõ ràng buộc không thỏa, không tự thay thành viên.

### 4.3 Ràng buộc và chỉ mục

- Duy nhất theo `operators(external_id)`, `operator_versions(operator_id, game_version_id)`, `operator_localizations(operator_version_id, locale)` và `player_operators(player_profile_id, operator_id)`. Kiểm tra `level >= 1` và khoảng độ hiếm đã xác minh.
- Khi xóa hồ sơ, xóa theo các dòng roster của hồ sơ đó. Bảo toàn catalog, `operators` và lịch sử phiên bản.
- Xem xét chỉ mục `operator_versions(game_version_id, rarity, element, profession)`, `operator_localizations(locale, name)` và GIN cho hai mảng thẻ hiệu ứng. Đo bằng `EXPLAIN` trước khi kết luận hiệu quả.
- Mỗi thay đổi schema có một revision Alembic. Kiểm tra `upgrade` rồi `downgrade` trên DB trống.

### 4.4 Sơ đồ quan hệ

Sơ đồ lược bớt các liên kết nguồn và phiên bản lặp lại.

```mermaid
erDiagram
    GAME_VERSIONS ||--o{ SYNC_RUNS : versions
    DATA_SOURCES ||--o{ SYNC_RUNS : records
    OPERATORS ||--o{ OPERATOR_VERSIONS : "has versions"
    GAME_VERSIONS ||--o{ OPERATOR_VERSIONS : contains
    OPERATOR_VERSIONS ||--o{ OPERATOR_LOCALIZATIONS : has
    OPERATOR_VERSIONS ||--o{ OPERATOR_STATS : has
    OPERATOR_VERSIONS ||--o{ SKILLS : owns
    SKILLS ||--o{ SKILL_EFFECTS : produces
    GAME_VERSIONS ||--o{ WEAPONS : contains
    WEAPONS ||--o{ WEAPON_EFFECTS : provides
    GAME_VERSIONS ||--o{ GEAR_SETS : contains
    GEAR_SETS ||--o{ GEAR_ITEMS : contains
    PLAYER_PROFILES ||--o{ PLAYER_OPERATORS : owns
    OPERATORS ||--o{ PLAYER_OPERATORS : references
```

<a id="thuat-toan"></a>

## 5. Phân tích và xếp hạng đội hình

### 5.1 Mô hình tương tác

Vai trò có thể khai báo trong catalog hoặc suy ra theo quy tắc cấu hình. Một nhân vật có thể giữ nhiều vai trò. Các nhãn như sát thương, hỗ trợ, duy trì và khống chế là ví dụ thiết kế cần đối chiếu với dữ liệu game.

Mỗi hiệu ứng có loại (`effect_type`), tham số (`parameters`), điều kiện kích hoạt (`conditions`), thẻ tạo ra (`provides`) và thẻ cần có (`requires`). Các loại minh họa gồm `APPLY_STATUS`, `CONSUME_STATUS`, `DAMAGE_BUFF`, `DEFENSE_BUFF`, `HEAL`, `SHIELD`, `RESOURCE_GAIN` và `CROWD_CONTROL`.

**Ví dụ giả lập.** A tạo `status:X` và B cần `status:X`. Khi điều kiện tương thích, ghi nhận cạnh có hướng A → B. Chiều B → A phải được kiểm tra riêng. Lưu thẻ và kỹ năng liên quan để giải thích điểm phối hợp (synergy).

### 5.2 Luồng xử lý

```mermaid
flowchart TD
    A[Nhận roster, mục tiêu và ràng buộc] --> B[Kiểm tra đầu vào và phiên bản]
    B --> C[Lọc nhân vật và tính tương tác từng cặp]
    C --> D[Sinh đội hợp lệ hoặc nhận đội tự chọn]
    D --> E[Tính điểm và lưu bằng chứng]
    E --> F[Xếp hạng Top-K hoặc trả phân tích một đội]
    F --> G[Sinh lý do theo mẫu]
    G --> H{Bật LLM?}
    H -->|Có| I[Diễn giải và kiểm tra đầu ra]
    H -->|Không| J[Trả kết quả theo mẫu]
    I -->|Không hợp lệ hoặc lỗi| J
    I -->|Hợp lệ| K[Trả kết quả kèm diễn giải AI]
```

**Ràng buộc cứng.** Đội phải đủ số thành viên, không trùng nhân vật, thuộc roster khả dụng, có đủ nhân vật bắt buộc và loại hết nhân vật bị cấm. Kích thước đội cấu hình được, mặc định 4 để thử nghiệm và **cần xác minh** trước khi coi là quy tắc game. Báo rõ khi ràng buộc mâu thuẫn hoặc không có đội hợp lệ.

### 5.3 Tính điểm

```text
Score(T) = w1*R(T) + w2*S(T) + w3*C(T) + w4*O(T) - w5*P(T)
```

#### 5.3.1 Cấu hình mục tiêu

Cả `recommend` và `analyze` dùng `goal` để chọn cấu hình trong `backend/config/goals.yaml`. Mỗi mục tiêu xác định yêu cầu vai trò, hiệu ứng ưu tiên và mức phạt. Tên gọi và số liệu sau chỉ minh họa cấu trúc, cần xác minh trước khi áp dụng cho game.

```yaml
# backend/config/goals.yaml  (giá trị minh họa, cần xác minh)
goals:
  burst_damage:
    label: "Sát thương bùng nổ"
    role_requirements:            # dùng cho R(T)
      - { role: damage,  min: 2 }
      - { role: support, min: 1 }
    effect_preferences:           # dùng cho O(T), mỗi giá trị thuộc [0, 1]
      DAMAGE_BUFF: 1.0
      APPLY_STATUS: 0.6
      CONSUME_STATUS: 0.6
    penalties:                    # dùng cho P(T)
      role_caps: { damage: 3 }
      role_cap_penalty: 1.0
      conflict_penalty: 1.0
      p_max: 4.0
  sustain:
    label: "Duy trì và sống sót"
    role_requirements:
      - { role: sustain, min: 1 }
      - { role: damage,  min: 1 }
    effect_preferences:
      HEAL: 1.0
      SHIELD: 1.0
      DEFENSE_BUFF: 0.7
    penalties:
      role_caps: { sustain: 3 }
      role_cap_penalty: 1.0
      conflict_penalty: 1.0
      p_max: 4.0
```

**Kiểm tra khi khởi động**

- Tổng các mức tối thiểu `min` không vượt quá kích thước đội mặc định. Kiểm tra lại với `k` thực tế khi người dùng đổi kích thước đội.
- Vai trò và loại hiệu ứng phải có trong danh mục đã khai báo. Mỗi giá trị ưu tiên thuộc [0, 1] và phải có ít nhất một giá trị dương để chuẩn hóa.
- Các mức phạt, giới hạn vai trò và trọng số tương tác không âm. Yêu cầu `p_max > 0` và `e_max > 0`.
- Nếu cấu hình sai, dừng khởi động và nêu rõ trường lỗi. Nếu tham số yêu cầu không hợp lệ, từ chối yêu cầu đó.

#### 5.3.2 Thành phần điểm

Với đội `T` có `k ≥ 1` thành viên, `count_r(T)` là số thành viên có vai trò `r`. Mỗi thành phần dưới đây nằm trong [0, 1].

| Thành phần | Định nghĩa | Quy ước biên |
|---|---|---|
| R(T) · Vai trò | Với mỗi yêu cầu i, cộng `min(count_{r_i}(T), min_i)` rồi chia tổng này cho tổng các `min_i` | R = 1 nếu không yêu cầu vai trò nào |
| S(T) · Phối hợp | Tổng `M[a][b]` trên các cặp có thứ tự `a ≠ b` trong đội, chia cho `Smax = k(k−1)·e_max` | S = 0 khi k = 1 |
| C(T) · Combo | Khi chưa triển khai, đặt `C = 0` và `w3 = 0`. Khi triển khai, chuẩn hóa về [0, 1] | Thêm cảnh báo khi `w3 = 0` |
| O(T) · Mục tiêu | Trung bình `fit(m)` của các thành viên | Thiếu hiệu ứng thì `fit(m) = 0` |
| P(T) · Điểm phạt | `min(1, (số_phạt_vai_trò + số_phạt_xung_đột) / p_max)` | Không có vi phạm thì P = 0 |

**Ma trận tương tác.** Với từng cặp có hướng `(a, b)`, cộng trọng số các cặp hiệu ứng tương thích ở mục 5.1, rồi giới hạn tổng ở `e_max`. Trọng số mỗi cặp hiệu ứng và `e_max` đều mặc định bằng 1. Tính độc lập `M[a][b]` và `M[b][a]`. Lưu thẻ và kỹ năng làm bằng chứng cho từng giá trị khác 0.

**Độ phù hợp mục tiêu.** Gọi `E(m)` là tập hiệu ứng kỹ năng của nhân vật `m` tại phiên bản đã chọn và `pref_g` là bảng ưu tiên của mục tiêu. Tính trước một lần cho mỗi nhân vật có hiệu ứng.

```text
fit(m) = tổng_{e thuộc E(m)} pref_g[effect_type(e)] / ( |E(m)| * max(pref_g) )
```

Loại hiệu ứng ngoài bảng ưu tiên nhận 0. Nếu `E(m)` rỗng, vẫn xét nhân vật, đặt `fit(m) = 0` và các tương tác liên quan bằng 0, đồng thời cảnh báo thiếu dữ liệu.

**Điểm phạt.**

```text
số_phạt_vai_trò    = role_cap_penalty * tổng_r max(0, count_r(T) - cap_r)
số_phạt_xung_đột   = conflict_penalty * số cặp {a, b} trong T bị khai báo xung đột
```

Chỉ tính vai trò có giới hạn khai báo trong `role_caps`. Mỗi cặp nhân vật xung đột tài nguyên hoặc điều kiện được tính một lần, không phân biệt thứ tự. Không có dữ liệu xung đột thì phần phạt này bằng 0.

#### 5.3.3 Trọng số và thứ tự xếp hạng

- **Trọng số.** Mọi `w_i` không âm. Khuyến nghị `w1 + w2 + w3 + w4 = 1` để tổng điểm nằm trong `[−w5, 1]`. Không bắt buộc `w5` thuộc [0, 1]. Kiểm tra điều kiện không âm khi nạp `backend/config/weights.yaml`, hoặc khi người dùng gửi `weights` trong yêu cầu. Trả lại trọng số thực dùng trong `weights_used`.
- **So sánh.** Làm tròn tổng điểm và S đến 6 chữ số thập phân khi xếp hạng. Ưu tiên tổng điểm giảm dần, sau đó S giảm dần, cuối cùng so sánh từ điển dãy `operator_id` đã sắp tăng dần. Dùng cùng quy tắc cho vét cạn, heap và cắt nhánh.

Đây là mô hình chấm điểm của đồ án. Trọng số cần được đánh giá thực nghiệm theo mục 7.2.

### 5.4 Tìm Top-K và tối ưu

Với N nhân vật khả dụng và đội k người, số tổ hợp trước khi áp dụng các ràng buộc khác là C(N, k).

| N | 20 | 30 | 40 | 50 |
|---|---:|---:|---:|---:|
| Số đội khi k = 4 | 4.845 | 27.405 | 91.390 | 230.300 |

1. Lọc nhân vật bị loại, cố định thành viên bắt buộc rồi sinh tổ hợp cho các vị trí còn lại.
2. Tính trước ma trận tương tác N × N. Dùng vét cạn làm mốc kiểm chứng và giữ K đội tốt nhất bằng min-heap.
3. Khi heap đủ K đội, có thể áp dụng cắt nhánh theo cận trên dưới đây.
4. Với roster lớn hơn, có thể thử beam search hoặc local search. Báo cáo cả thời gian và chênh lệch chất lượng so với vét cạn.

#### Cắt nhánh và tính đúng đắn (nâng cao)

**Thiết lập.** Đội dở dang `U` có `m` thành viên, `m < k`, gồm các nhân vật bắt buộc và các nhân vật đã chọn trong lần duyệt hiện tại. Thành viên còn lại lấy từ tập ứng viên của nhánh đó. Gọi `T` là đội hoàn chỉnh bất kỳ thỏa `U ⊆ T`.

Gọi `s_in(U)` là tổng `M[a][b]` trên các cặp có thứ tự khác thành viên trong `U`. Đã có `m(m−1)` cặp, mỗi cặp còn thiếu đóng góp tối đa `e_max`. Với `k ≥ 2`, tính cận trên như sau.

```text
S_ub(U)  = ( s_in(U) + e_max * ( k(k-1) - m(m-1) ) ) / Smax
UB(U)    = w1 * 1 + w2 * min(1, S_ub(U)) + w3 * 1 + w4 * 1 - w5 * P(U)
```

Với `k = 1`, đặt `S_ub = 0`. Tính `P(U)` theo cùng quy tắc và cùng `p_max` như đội đủ người.

**Vì sao cận trên hợp lệ**

- R, C và O đều không vượt quá 1.
- Các tương tác cố định, không âm và bị chặn bởi `e_max`. Tổng trên đội hoàn chỉnh không vượt quá `s_in(U) + e_max · (k(k−1) − m(m−1))`, nên `S(T) ≤ min(1, S_ub(U))`.
- Thêm thành viên chỉ có thể giữ nguyên hoặc tăng số lần vượt giới hạn vai trò và số cặp xung đột. Mức phạt không âm nên `P(T) ≥ P(U)`.
- Vì mọi `w_i ≥ 0`, cộng các bất đẳng thức theo trọng số cho `Score(T) ≤ UB(U)`.

**Quy tắc cắt.** Khi heap đủ K đội, gọi `s_K` là điểm đã làm tròn của đội thứ K. Chỉ cắt nếu `round(UB(U), 6) < s_K − ε` với `ε = 1e-9`. Luôn giữ nhánh có thể bằng điểm sau làm tròn vì tiêu chí phụ có thể thay đổi thứ tự.

**Giới hạn.** Cận có thể lỏng khi `w1`, `w3` hoặc `w4` lớn. Có thể chặn O bằng `(tổng fit(U) + (k − m) · fit_max_ứng_viên) / k` hoặc giảm cận cho S bằng giá trị lớn nhất trên mọi cặp còn có thể bổ sung, kể cả cặp giữa thành viên đã chọn và ứng viên. Mỗi thay đổi cần được chứng minh lại và kiểm thử theo mục 7.

### 5.5 Giải thích và tính năng mở rộng

**Bắt buộc.** Sinh `explanation_items` từ điểm thành phần và bằng chứng, sau đó hiển thị theo mẫu. Ví dụ minh họa cho một thành phần như sau.

```json
{"component":"synergy","value":0.62,"evidence":["A -> B","status:X"]}
```

**LLM tùy chọn.** Chỉ gửi dữ liệu có cấu trúc đã truy xuất và tính toán. Yêu cầu kết quả theo schema, kiểm tra tên nhân vật, kỹ năng và mọi con số với đầu vào. Nếu sai, quá hạn hoặc dịch vụ lỗi, giữ lời giải thích theo mẫu. Đánh dấu rõ văn bản do AI diễn giải. LLM không tham gia tính điểm.

**Build và combo nâng cao.** Chấm vũ khí, trang bị theo vai trò, chỉ số ưu tiên, hiệu ứng bộ, đội hình và quyền sở hữu nếu có dữ liệu. Với combo, dựng đồ thị phụ thuộc giữa kỹ năng tạo và dùng hiệu ứng, sắp xếp topo rồi kiểm tra chu trình, tài nguyên, thời gian hồi và điều kiện kích hoạt. Nêu rõ giới hạn của mô hình khi thiếu dữ liệu.

<a id="api"></a>

## 6. Hợp đồng API

Các đường dẫn sau dùng tiền tố `/api/v1` của ứng dụng. Phân trang bằng `limit` và `offset`. Lỗi trả JSON gồm `code`, `message`, `details` với mã HTTP phù hợp như 400, 404, 409, 422 hoặc 500.

| Phương thức | Đường dẫn | Chức năng |
|---|---|---|
| GET | `/health` | Kiểm tra backend và kết nối DB |
| GET | `/operators` | Tìm theo `q`, lọc theo `rarity, element, profession, weapon_type, game_version` |
| GET | `/operators/{id}` | Thông tin và chỉ số nhân vật |
| GET | `/operators/{id}/skills` | Kỹ năng và hiệu ứng |
| GET | `/weapons`, `/gear-sets` | Danh mục vũ khí và bộ trang bị |
| GET, POST | `/roster` | Xem danh sách hoặc thêm nhân vật |
| PATCH, DELETE | `/roster/{operator_id}` | Sửa hoặc xóa nhân vật khỏi roster |
| POST | `/teams/recommend` | Xếp hạng đội theo mục tiêu và ràng buộc |
| POST | `/teams/analyze` | Phân tích một đội người dùng chọn |
| GET | `/sync/runs` | Xem lịch sử nhập và đồng bộ |
| POST | `/builds/recommend` | Đề xuất trang bị, nâng cao |
| POST | `/combos/analyze` | Phân tích combo, nâng cao |

- Các API đọc catalog và hai API đội hình dùng `game_version` tùy chọn theo mục 4.2. Mỗi phản hồi cho biết `data_version` thực dùng.
- `recommend` và `analyze` đều yêu cầu `goal`. Có thể gửi `weights` để ghi đè trọng số mặc định. Cả hai phải dùng cùng cấu hình khi so sánh một đội.
- `recommend` nhận thêm `constraints` gồm `must_include` và `exclude`, `team_size` và `top_k`. Kích thước đội và số kết quả phải là số nguyên dương.
- `analyze` nhận thêm `operator_ids` và lấy `k` theo số thành viên của đội hợp lệ.
- Mỗi kết quả đội cần nêu thành viên, vai trò và các trường `score`, `breakdown` gồm R/S/C/O/P, `weights_used`, `data_version`, `warnings`, `explanation_items`, `explanation_text` (có thể null), `is_sample_data`.
- Kiểm thử hợp đồng với OpenAPI. Trước khi triển khai, chốt cách xác định hồ sơ hiện hành, cách công bố nguồn và `last_synced`, cùng giao diện nhập lô dành cho quản trị viên.

<a id="kiem-thu"></a>

## 7. Kiểm thử và đánh giá

### 7.1 Ma trận kiểm thử

| Nhóm | Ca kiểm thử chính | Kết quả cần chứng minh |
|---|---|---|
| Thuật toán | Đội rỗng, một người, trùng vai trò, thiếu hiệu ứng, thiếu vai trò, ràng buộc mâu thuẫn | Từng thành phần đúng quy tắc, đội vi phạm bị loại |
| Cấu hình | Tổng mức tối thiểu vượt k, vai trò hoặc hiệu ứng lạ, ưu tiên toàn 0, `p_max = 0`, `e_max = 0` hoặc trọng số âm | Dừng khởi động khi cấu hình sai, từ chối tham số yêu cầu sai |
| Điểm thành phần | Đội dựng tay cho R, S, O, P ở hai biên 0 và 1, không yêu cầu vai trò, k = 1, thiếu hiệu ứng, tắt combo | Đúng công thức mục 5.3, không chia cho 0, đủ cảnh báo |
| Synergy | Không có cạnh, một chiều, hai chiều, tự tham chiếu | Với tương tác một chiều, `M[a][b] ≠ M[b][a]`. Truy được bằng chứng và loại tự tương tác |
| Xếp hạng | Bằng điểm, đảo thứ tự đầu vào, lặp theo NFR-03 | Kết quả và thứ tự ổn định |
| Cận trên | N ≤ 12, k = 4, nhiều bộ trọng số và ma trận M ngẫu nhiên có hạt giống cố định | Với từng U có thể hoàn thành, vét cạn mọi đội mở rộng và kiểm tra `UB(U) ≥ max Score(T)` |
| Tối ưu | So sánh vét cạn và cắt nhánh trên dữ liệu có nhiều đội bằng điểm, kể cả sau khi làm tròn | Top-K giống hệt, kể cả thứ tự |
| DB và import | PostgreSQL thật trong container, sai kiểu, thiếu trường, trùng khóa, lỗi giữa lô, thay phiên bản | Hoàn tác đúng, giữ dữ liệu cũ, migration hai chiều chạy được |
| Phiên bản | Nhập bản mới, phân tích cùng roster trên hai phiên bản, thử nhân vật bị gỡ hoặc thiếu dòng phiên bản | Roster và dữ liệu cũ nguyên vẹn. Trả đúng `data_version`, không lẫn dữ liệu, loại nhân vật không khả dụng kèm cảnh báo |
| API đội hình | Phân tích lại một đội được đề xuất với cùng mục tiêu, trọng số và phiên bản | Điểm và từng thành phần trùng khớp |
| API và roster | CRUD, phân trang, lọc, mã lỗi, lỗi 422, schema phản hồi | Đúng hợp đồng, không lẫn dữ liệu giữa hồ sơ |
| Giải thích | Tắt LLM, giả lập timeout, sai tên hoặc số liệu | Giữ kết quả thuật toán và lời giải thích theo mẫu |
| Bảo mật | Rà soát endpoint, cấu hình, log và lỗi trả về | Không thu thập thông tin đăng nhập game hoặc làm lộ bí mật |

Nâng cao có thể dùng Hypothesis để kiểm tra miền giá trị, tính bất biến khi hoán vị và ràng buộc cứng. Dùng Playwright kiểm thử từ chọn roster đến xem giải thích. Chạy lint và test qua GitHub Actions khi push.

<a id="danh-gia-thuc-nghiem"></a>

### 7.2 Đánh giá thực nghiệm

Ghi phương pháp, dữ liệu, cấu hình, kết quả và hạn chế vào `docs/evaluation-report.md`.

- **Ca có đáp án kỳ vọng (golden cases).** Viết trước 3 ca nhỏ, mở rộng đến ít nhất 15 ca trong MVP. Ví dụ, nếu chỉ một đội đủ vai trò và các điểm khác bằng nhau, đội đó phải đứng đầu khi `w1 > 0`. Báo cáo số ca đạt trên tổng số.
- **Hiệu năng.** Đo với N = 10, 20, 30, 40 và k = 4. Lặp nhiều lần, ghi K, máy đo, số lần chạy, trung bình và p95. Vẽ thời gian theo N, so sánh vét cạn và cắt nhánh nếu có, đối chiếu NFR-01 và NFR-02 bằng các phép đo tương ứng. Báo cáo tỷ lệ nhánh bị cắt theo N và bộ trọng số.
- **Độ nhạy.** Thay từng trọng số ±20%, giữ các yếu tố còn lại cố định và ghi thay đổi của Top-K.
- **Đóng góp từng thành phần (ablation).** Lần lượt tắt S, O, P và so sánh thứ hạng với cấu hình gốc.
- **Đánh giá người chơi.** Nếu thực hiện, mời 5–10 người chấm độ hợp lý và dễ hiểu theo thang 1–5. Nêu trung bình, cỡ mẫu và giới hạn suy rộng.

**Bộ dữ liệu dùng chung cho 7.4–7.6.** Mỗi ca có mã, roster, phiên bản dữ liệu, mục tiêu, ràng buộc, K, trọng số và kết quả kỳ vọng. Ghi dự đoán trước khi chạy. Lưu điểm thành phần và thứ tự Top-K gốc cho từng ca. Với 7.5, mỗi lần chỉ thay một trọng số ±20% so với gốc, đánh dấu trọng số bằng 0 vì phép nhân không làm thay đổi nó. Với 7.6, mỗi lần trở về cấu hình gốc rồi tắt riêng S, O hoặc P. Đối chiếu đội đứng đầu, thành viên Top-K thay đổi và lý do từ điểm thành phần. Ghi kết quả theo mã ca để tái lập và tránh tạo ba bộ dữ liệu khác nhau.

Tỷ lệ vượt qua ca kiểm thử chỉ phản ánh bộ quy tắc đã thiết kế. Chưa có chuẩn chính thức để suy ra tỷ lệ tối ưu trong thực chiến.

<a id="bao-mat"></a>

## 8. Rủi ro và bảo mật

| Rủi ro | Biện pháp |
|---|---|
| Chưa có API hoặc quyền tái sử dụng chưa rõ | Dùng file có nguồn hợp lệ, giữ adapter tách biệt, dùng hình thay thế khi chưa có quyền sử dụng tài nguyên |
| Game cập nhật hoặc dữ liệu thiếu | Quản lý phiên bản, giữ lịch sử, hiển thị nguồn và cảnh báo |
| Quá nhiều tổ hợp | Lọc sớm, tính trước tương tác, giới hạn Top-K và đo hiệu quả cắt nhánh |
| Trọng số chưa hợp lý | Cấu hình ngoài mã, dùng golden cases, độ nhạy và phản hồi người chơi |
| LLM tạo thông tin sai | Kiểm tra đầu ra và quay về mẫu ở mục 5.5 |
| Lộ dữ liệu hoặc bí mật | Thu thập tối thiểu, tách hồ sơ, kiểm tra cấu hình và log |

**Giới hạn tích hợp.** Không đăng nhập hộ, thu thập mật khẩu, cookie hay token game, đọc bộ nhớ, chèn mã, điều khiển nhân vật, khai thác endpoint nội bộ hoặc đảo ngược giao thức riêng khi chưa được phép. Không tự đoán endpoint.

**Bảo vệ ứng dụng.** Loại `.env` khỏi Git, dùng giá trị minh họa trong `.env.example`. Kiểm tra đầu vào bằng Pydantic, giới hạn kích thước yêu cầu, chỉ cho phép origin của frontend qua CORS. Ẩn stack trace và lọc bí mật khỏi log. Khi bật LLM, giới hạn tần suất gọi. Có thể bổ sung `pip-audit` và `npm audit`.

<a id="ke-hoach"></a>

## 9. Kế hoạch 12 tuần và backlog

Thời lượng là giả định để lập kế hoạch. Mỗi mốc có đầu ra kiểm tra được.

| Tuần | Công việc | Điều kiện hoàn thành |
|---|---|---|
| 1 | Giai đoạn 1 · Nguồn và nền tảng | Có kết luận ban đầu về nguồn, monorepo, PostgreSQL qua Docker Compose, migration và test health. Next.js gọi được FastAPI và backend kết nối DB |
| 2–3 | Giai đoạn 2 · Catalog | Có schema, seed, import và test rollback. API cùng UI danh sách, chi tiết, tìm kiếm, bộ lọc hiển thị đúng nguồn và phiên bản |
| 4 | Giai đoạn 3 · Roster | CRUD thủ công theo hồ sơ, kiểm tra khóa duy nhất và tính ổn định khi đổi phiên bản |
| 5–7 | Giai đoạn 4 · Thuật toán | Chạy được recommend và analyze, kiểm tra cấu hình mục tiêu, có điểm thành phần, test tính xác định và đo hiệu năng. Nếu cắt nhánh, đối chiếu với vét cạn |
| 8 | Giai đoạn 5 · Build và combo, nâng cao | Kiểm thử tính điểm trang bị và thứ tự kỹ năng cho phần đã triển khai, ghi giới hạn |
| 9 | Giai đoạn 6 · Giải thích | Có giải thích theo mẫu khi tắt LLM. Nếu bật, vượt qua test đầu ra sai và timeout |
| 10 | Hoàn thiện giao diện | Xem được điểm, lý do, cảnh báo dữ liệu, trạng thái tải và lỗi |
| 11 | Giai đoạn 7 · Đánh giá và phát hành thử | Có benchmark, báo cáo đánh giá, rà soát bảo mật, truy vấn và hướng dẫn cài đặt |
| 12 | Đóng gói và bảo vệ | Có bản chạy thử, báo cáo, slide và kịch bản đã diễn tập |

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
2. Điền mẫu yêu cầu trong `mau-yeu-cau-va-bao-cao.md`. Đường dẫn chỉ là gợi ý theo bản đồ thư mục. Các đường dẫn rút gọn tính từ `backend/app/` hoặc `frontend/src/`, còn `tests/` và `config/` phía Python tính từ `backend/`. Các API dùng tiền tố `/api/v1`.
3. Mỗi chức năng có test riêng và chạy lại test cũ. Khi vượt khoảng 5 file mã nguồn hoặc 300 dòng, đề xuất tách thành các phần có thể kiểm chứng riêng như model và schema, repository, service, route, giao diện. Không tự triển khai phần tiếp theo.
4. Cột trạng thái dùng `[ ]` cho việc chưa nghiệm thu, kể cả khi đã có một phần mã. Chỉ đổi thành `[x]` khi đủ bằng chứng. Ghi ngày và commit đã xác minh khi có. Ghi diễn giải, kết quả kiểm tra và giới hạn trong [nhật ký học tập](update.md). Đây là danh sách theo dõi chính thay cho bản nhập `backlog_chuc_nang.md`.

<a id="quyet-dinh"></a>

### 9.2 Các quyết định cần chốt

Chỉ triển khai phần phụ thuộc sau khi người phụ trách chốt quyết định tương ứng. Các ví dụ cấu hình trong đặc tả vẫn cần xác minh.

| Mã | Nội dung cần xác nhận | Công việc phụ thuộc |
|---|---|---|
| D1 | **Đã chốt (2026-12-21):** Người phụ trách duyệt [nguồn dữ liệu](data-source.md): MVP dùng dữ liệu mẫu (`data/seed/`, `is_sample = true`), nguồn chính thức chỉ để đối chiếu, chưa nhập catalog thật hay đồng bộ tài khoản. | 2.6, 2.12 (đủ điều kiện với dữ liệu mẫu; dữ liệu thật giữ trạng thái chờ quyền) |
| D2 | Danh mục vai trò và loại hiệu ứng có căn cứ | 2.4, 2.6, 2.12, 4.1 và các mục từ 4.4 liên quan |
| D3 | Kích thước đội mặc định. Giá trị 4 hiện dùng để thử. | 4.1, 4.12, 4.14 |
| D4 | Cách xác định hồ sơ hiện hành, ví dụ hồ sơ mặc định hoặc header | Từ 3.1 |
| D5 | Ai được nhập dữ liệu và bằng cách nào. CLI là đề xuất đang chờ duyệt. | 2.11 |
| D6 | Danh sách mục tiêu và yêu cầu vai trò của từng mục tiêu | 4.1, 4.23 |
| D7 | Quy tắc chọn phiên bản mặc định, gồm xử lý khi thiếu hoặc có nhiều ứng viên theo mục 4.2 | 2.13 |

**Đã chốt và triển khai.** FastAPI kết nối khi cần, bật `pool_pre_ping`. [Health API](health.md) vẫn phản hồi 503 khi PostgreSQL chưa sẵn sàng và tự phục hồi. Next.js gọi FastAPI từ server. Test frontend dùng Node.js tích hợp tại `frontend/src/lib/api.test.mjs`.

**Đã chốt về đánh giá.** Các mục 7.4, 7.5 và 7.6 thuộc MVP. Dùng chung bộ ca kiểm thử, lưu kết quả gốc trước khi thay trọng số hoặc tắt một thành phần. Xem [mục 7.2](#danh-gia-thuc-nghiem).

### 9.3 Thứ tự và phân công

- Luồng chính đi từ nền tảng đến schema, nhập dữ liệu, catalog theo phiên bản, roster, thuật toán, giải thích và đánh giá. Phụ thuộc ở từng dòng quyết định khi nào có thể bắt đầu.
- Từ tuần 2, chuẩn bị D2, D3, D6 và phác thảo 4.0. Hoàn tất 4.0 sau khi có 2.12 và trước khi lập trình thuật toán.
- Nếu người phụ trách chia việc, có thể làm giao diện 2.20–2.23 cùng importer 2.7–2.11 khi đã có các API tương ứng. Các điểm 4.6–4.10 có thể chia sau khi có kiểu dữ liệu, vai trò và ma trận mà từng mục cần.
- Khi thiếu thời gian, cắt theo thứ tự Phase 5, 6.5–6.8, 7.12–7.14. Giữ các mục MVP, đặc biệt 1.2, 2.8, 4.0, 4.15, 4.18 và 7.9.

### 9.4 Danh sách công việc và tiêu chí nghiệm thu

<a id="phase-b"></a>

#### Hạ tầng hỗ trợ

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | B.1 | MVP | **Script kiểm tra cấu trúc**<br>`scripts/check_structure.py` | 1.1 | Báo lỗi với file `_old/_copy/_final`, `.env` bị theo dõi bởi Git, và import cấm trong algorithms/. Có test bằng thư mục mẫu. |
| [ ] | B.2 | NC | **Hợp đồng import bằng import-linter**<br>`cấu hình import-linter (backend)` | 1.4 | Lệnh chạy báo vi phạm nếu algorithms/ import sqlalchemy, httpx, models, repositories, services hoặc api. |
| [ ] | B.3 | NC | **Pre-commit**<br>`.pre-commit-config.yaml` | B.1 | Commit bị chặn khi script cấu trúc hoặc lint lỗi. |

<a id="phase-1"></a>

#### Phase 1 · Nền tảng

**Đối chiếu ngày 2026-12-21.** Đã hoàn tất đủ **10/10 mục Phase 1** (`1.1`–`1.10`) và nghiệm thu E2E trình duyệt thật (`5/5` Playwright trên môi trường cô lập `a9e-e2e`). Mục `1.2` đã được người phụ trách chốt quyết định **D1** (MVP dùng dữ liệu mẫu, nguồn chính thức chỉ để đối chiếu, chưa nhập catalog thật hay đồng bộ tài khoản, ghi nhận tại `docs/data-source.md`). Toàn bộ nền tảng Git sạch (`1.1`), PostgreSQL Docker Compose giữ dữ liệu (`1.3`), FastAPI + Health API + chuẩn lỗi JSON + Alembic (`1.4`–`1.7`), Next.js + trang trạng thái (`1.8`–`1.9`) và README dựng thư mục sạch trong `70.3s` (`1.10`) đều đã có bằng chứng kiểm chứng.

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [x] 2026-12-21<br>Git sạch + check-ignore .env + 3/3 test | 1.1 | MVP | **Khởi tạo Git và khung repo**<br>`.gitignore, .env.example, khung thư mục (mục 3.2), AGENTS.md, tests/unit/test_repo_setup.py` | không | Git sạch sau khi hoàn tất, có AGENTS.md ở gốc và `git check-ignore --no-index .env` xác nhận quy tắc bỏ qua mà không tạo file bí mật. |
| [x] 2026-12-21<br>Đã chốt D1 bởi người phụ trách | 1.2 | MVP | **Bảng xác minh nguồn dữ liệu (người làm, không giao AI điền kết luận)**<br>`docs/data-source.md` | không | Có ít nhất một nguồn được kiểm tra, ghi ngày, trích điều khoản, quyết định dùng/chờ/loại. Chốt D1. |
| [x] 2026-12-21<br>pgdata giữ dữ liệu + 3 test mới + 3/3 test DB | 1.3 | MVP | **PostgreSQL qua Docker Compose**<br>`docker-compose.yml, .env.example, README.md, tests/integration/test_postgres_compose.py` | 1.1 | `docker compose up -d` chạy, kết nối qua biến môi trường, kiểm chứng dữ liệu được giữ sau khi dừng và chạy lại, có hướng dẫn xóa volume thử nghiệm khi cần. |
| [x] 2026-12-21<br>665ebb4, a39a1f7 | 1.4 | MVP | **Khung FastAPI và cấu hình**<br>`backend/app/main.py, core/database.py, backend/requirements.txt` | 1.1 | Uvicorn chạy, /docs mở được. Kết nối DB lười (không kết nối khi khởi động), pool_pre_ping bật. Cấu hình đọc từ biến môi trường. |
| [x] 2026-12-21<br>a39a1f7 | 1.5 | MVP | **Health API (đã chốt phương án 503)**<br>`api/v1/health.py, schemas/health.py, tests/api/test_health.py` | 1.3, 1.4 | GET /api/v1/health trả 200 khi SELECT 1 thành công. 503 kèm trạng thái backend và database khi lỗi. Không có stack trace. Tự hồi phục khi DB bật lại (test bằng giả lập lỗi). |
| [x] 2026-12-21<br>12 test mới đạt; tổng API 15/15; DB thật chưa đạt do môi trường | 1.6 | MVP | **Định dạng lỗi JSON thống nhất**<br>`core/errors.py, schemas/error.py, tests/api/test_errors.py` | 1.4 | 404, 422, 500 và lỗi DB đều trả {code, message, details}. 500 không lộ stack trace. |
| [x] 2026-12-21<br>e36b87f | 1.7 | MVP | **Khởi tạo Alembic**<br>`alembic.ini, alembic/env.py, revision đầu rỗng` | 1.3, 1.4 | `alembic upgrade head` rồi `downgrade base` chạy trên DB trống. Test tự động chạy cả hai chiều. |
| [x] 2026-12-21<br>025c3ce | 1.8 | MVP | **Khởi tạo Next.js (React, TypeScript, Tailwind)**<br>`frontend/ (sinh tự động)` | 1.1 | `npm run build` và lint đạt. Trang mặc định chạy. Không thêm thư viện ngoài trình khởi tạo. |
| [x] 2026-12-21<br>a6f1e57 | 1.9 | MVP | **Trang trạng thái hệ thống**<br>`frontend/src/app/page.tsx, lib/api.ts, components/ui/RefreshButton.tsx, lib/api.test.mjs, .env.example` | 1.5, 1.8 | Trang chủ hiển thị trạng thái backend và database gọi từ server. 503, lỗi mạng và quá thời gian đều hiển thị lỗi rõ, không sập trang. Nút kiểm tra lại hoạt động. Test Node chạy được. |
| [x] 2026-12-21<br>dựng thư mục sạch 70.3s (1.17 phút) + 27/27 BE + 8/8 FE | 1.10 | MVP | **README chạy môi trường (NFR-08)**<br>`README.md, docs/health.md, tests/unit/test_readme_setup.py, data/imports/README.md, scripts/.gitkeep` | 1.5, 1.9 | Người khác làm theo README dựng được môi trường trên thư mục sạch trong dưới 15 phút. README nêu rõ đây là công cụ không chính thức. |

<a id="phase-2"></a>

#### Phase 2 · Catalog

**Mô hình dữ liệu · mỗi nhóm bảng có một migration**

| Trạng thái | Mã | Mức | Công việc và file gợi ý | Phụ thuộc | Tiêu chí hoàn thành |
|---|---|---|---|---|---|
| [ ] | 2.1 | MVP | **Bảng phiên bản và nguồn**<br>`models/game_version.py, models/data_source.py, models/sync_run.py, migration` | 1.7 | Có game_versions (is_sample), data_sources, sync_runs. Upgrade/downgrade đạt. |
| [ ] | 2.2 | MVP | **Bảng nhân vật theo phiên bản**<br>`models/operator.py, migration` | 2.1 | Operators (external_id duy nhất), operator_versions (duy nhất theo operator_id + game_version_id, availability). Test ràng buộc. |
| [ ] | 2.3 | MVP | **Bảng bản địa hóa và chỉ số**<br>`models/operator_detail.py, migration` | 2.2 | Operator_localizations (duy nhất theo operator_version_id + locale), operator_stats (level >= 1). |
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

<a id="nghiem-thu"></a>

## 10. Nghiệm thu và bảo vệ

Checklist dưới đây tóm tắt các mốc chính. Khi nghiệm thu từng chức năng, dùng tiêu chí chi tiết tại [mục 9.4](#phase-b).

### 10.1 Checklist MVP

- [ ] README tái lập được môi trường, DB, migration và kết nối frontend → backend → DB.
- [ ] Có `docs/data-source.md`, lịch sử nhập, test rollback và cảnh báo dữ liệu mẫu. Chỉ dùng nguồn được phép.
- [ ] Tra cứu và xem chi tiết nhân vật, kỹ năng, lọc và phân trang hoạt động.
- [ ] Quản lý roster thủ công theo hồ sơ.
- [ ] Đề xuất Top-K và phân tích đội tự chọn có điểm thành phần, lý do và cảnh báo ngay cả khi tắt LLM.
- [ ] Có kết quả kiểm thử và số đo đối chiếu NFR-01 đến NFR-09, ghi rõ tiêu chí chưa đạt hoặc phần tùy chọn chưa triển khai.
- [ ] Báo cáo ít nhất 15 golden cases, độ nhạy từng trọng số và ablation trên cùng bộ dữ liệu (7.4–7.6).

### 10.2 Nâng cao theo thứ tự ưu tiên

- [ ] Cắt nhánh, đo hiệu năng và đối chiếu Top-K với vét cạn.
- [ ] Tích hợp LLM có kiểm tra đầu ra, dự phòng và test giả lập.
- [ ] Hoàn thành ít nhất một trong hai chức năng đề xuất build hoặc sắp thứ tự combo.
- [ ] Bổ sung kiểm thử thuộc tính, E2E, CI và đánh giá người chơi theo điều kiện thực tế.

### 10.3 Hồ sơ và kịch bản demo 7–10 phút

Bộ nộp gồm source code, README, `.env.example`, tài liệu nguồn, báo cáo đánh giá, báo cáo đồ án, slide và kịch bản demo. Báo cáo trình bày mục tiêu, yêu cầu, lựa chọn kiến trúc, thuật toán, thực nghiệm, hạn chế và hướng phát triển.

1. Mở catalog, chỉ ra nguồn, phiên bản và nhãn mẫu.
2. Tạo roster, chọn mục tiêu, chạy đề xuất và phân tích một đội.
3. Giải thích điểm bằng một tương tác cụ thể. Đổi ràng buộc hoặc trọng số rồi so sánh kết quả.
4. Tắt LLM để minh họa lời giải thích theo mẫu.
5. Trình bày test, benchmark và giới hạn của kết quả.

| Câu hỏi dự kiến | Bằng chứng nên trình bày |
|---|---|
| Dữ liệu từ đâu và có quyền dùng không? | Bảng xác minh nguồn, nhãn mẫu, lịch sử phiên bản và adapter tách biệt |
| Vì sao chọn thuật toán xác định? | Chưa có tập dữ liệu gán nhãn và chuẩn đánh giá đủ rõ cho học máy. Quy tắc hiện tại có thể truy vết và kiểm thử |
| Trọng số có hợp lý và đề xuất có tốt không? | Golden cases, độ nhạy, ablation và phản hồi nếu có |
| Làm sao xử lý LLM diễn giải sai? | Test sai tên hoặc số liệu, cơ chế kiểm tra và kết quả khi tắt LLM |
| Roster lớn hoặc game cập nhật thì sao? | Đồ thị thời gian chạy, đối chiếu tìm kiếm và quy trình nhập theo phiên bản |

<a id="phu-luc"></a>

## 11. Phụ lục

**Thuật ngữ.** Operator là nhân vật chơi được. Catalog là danh mục chung. Roster là danh sách nhân vật người chơi sở hữu. Gear set là bộ trang bị. Synergy là mức phối hợp hiệu ứng. Top-K là tối đa K phương án đứng đầu. Pruning là cắt nhánh tìm kiếm không thể lọt vào Top-K.

**Lộ trình học gợi ý**

1. Python, OOP, type hints → HTTP, REST, JSON → SQL và thiết kế quan hệ → Git.
2. FastAPI, Pydantic → SQLAlchemy, Alembic → Docker Compose và Pytest.
3. TypeScript, React → Next.js, Tailwind CSS → TanStack Query.
4. Tổ hợp và tối ưu → mô hình hóa hiệu ứng và quy tắc → tích hợp LLM sau khi kiểm thử được thuật toán nền.

**Buổi khởi động 30–60 phút.** Khởi tạo Git và khung thư mục ở mục 3, lập bảng xác minh nguồn ở mục 2, phác thảo vai trò và hiệu ứng có căn cứ, viết ba ca kiểm thử kỳ vọng trước khi lập trình thuật toán.
