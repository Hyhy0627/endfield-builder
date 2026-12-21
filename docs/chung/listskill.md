# Frontend Agent Skills Blueprint (`listskill.md`)

> **Hướng dẫn cho AI Agent (Antigravity / OpenAI Codex / Coding Agents):**
> Khi người dùng yêu cầu cài đặt lại bộ Frontend Skills theo file này cho một dự án mới, hãy:
> 1. Kiểm tra stack frontend của dự án (React/Next.js/Vue, có dùng Tailwind/shadcn hay không).
> 2. Cài đặt các skill trong mục **Dùng chung — Core Skills** vào thư mục `.agents/skills/<ten-skill>/` tại root của dự án *(cả **Antigravity** và **OpenAI Codex** đều dùng được)* — hoặc cài Global vào `~/.gemini/config/skills/` (Antigravity) / `~/.agents/skills/` (Codex) nếu người dùng muốn dùng chung mọi dự án. Các skill ở mục **Riêng cho Codex** là đề xuất bổ sung, không nằm trong script cài bộ dùng chung.
> 3. Nếu dự án mới có `components.json` / Tailwind + `shadcn/ui`, cài thêm skill **`shadcn`** ở mục **Optional Skills**.
> 4. Chạy bước **Xác minh cài đặt (Verify)** để kiểm tra sơ bộ các file `SKILL.md` và xóa thư mục tạm sau khi hoàn tất.
> 5. Trong dự án này, khi bộ skill thay đổi, báo các mục cần điều chỉnh cho người phụ trách. Chỉ sửa tài liệu chung này khi được yêu cầu rõ ràng.

---

## 1. Danh sách Skills

### Bộ skill dùng chung cho frontend

Bảng dưới đây liệt kê các lựa chọn cài đặt. Mỗi máy có thể dùng skill từ `.agents/skills/`, thư mục cá nhân hoặc plugin. Kiểm tra theo mục 3 trước khi kết luận skill có sẵn. Áp dụng [quyền sửa tài liệu](../../AGENTS.md#tai-lieu) khi đề xuất thay đổi danh sách.

| # | Tên Skill | Nguồn GitHub | Đường dẫn nguồn trong Repo | Vai trò chính |
|---|---|---|---|---|
| 1 | `ui-ux-pro-max` | `https://github.com/nextlevelbuilder/ui-ux-pro-max-skill` | `.claude/skills/ui-ux-pro-max` | Kho dữ liệu UI/UX tra cứu cục bộ (`scripts/search.py`): 80 style, 194 bảng màu, 74 font pairing, 141 UX guideline, 25 loại chart, 23 stack. |
| 2 | `frontend-design` | `https://github.com/anthropics/skills` | `skills/frontend-design` | Định hướng thẩm mỹ UI chuyên nghiệp, lập design token/typography/layout rõ ràng, tránh giao diện kiểu AI template đại trà. |
| 3 | `impeccable` | `https://github.com/pbakaus/impeccable` | `.agents/skills/impeccable` | Bộ quy tắc & công cụ review, audit, critique, polish UI/UX, typography, color, layout, motion, responsive và tối ưu độ tinh tế giao diện. |
| 4 | `vercel-react-best-practices` | `https://github.com/vercel-labs/agent-skills` | `skills/react-best-practices` | 70 quy tắc tối ưu hiệu năng React & Next.js từ Vercel Engineering (waterfall, bundle size, re-render, SSR/RSC...). |
| 5 | `web-design-guidelines` | `https://github.com/vercel-labs/agent-skills` | `skills/web-design-guidelines` | Audit giao diện web theo chuẩn Web Interface Guidelines (accessibility, keyboard, focus, form, UX best practices). |
| 6 | `vercel-composition-patterns` | `https://github.com/vercel-labs/agent-skills` | `skills/composition-patterns` | Thiết kế kiến trúc React component dễ mở rộng (compound components, tránh phình boolean props, tách state sạch sẽ). |
| 7 | `ponytail` *(bộ 7 skills)* | `https://github.com/DietrichGebert/ponytail` | `skills/ponytail*` (`ponytail`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`, `ponytail-review`, `ponytail-task-to-pr`) | Chế độ "lazy senior dev": thay đổi nhỏ gọn nhất giải quyết triệt để bài toán, tránh over-engineering, review code, audit toàn repo, quản lý nợ kỹ thuật (`shortcut:`). |
| 8 | `lucian-uxui` | `https://github.com/Seokwoooo/lucian-uxui` | `skills/lucian-uxui` | Tra cứu & chuyển thể bộ 480+ component/hiệu ứng tương tác không phụ thuộc từ Lucian UX/UI Prompt (`lucianlabs.dev/uxui-prompt`): nút bấm, toggle, toast, chart, hero, scroll/cursor motion, hỗ trợ light/dark & reduced motion. |
| 9 | `unslop` | `https://github.com/heydamir/unslop` | `skills/unslop` | Biến giao diện kiểu "AI vibecoded" thành UI có bản sắc thiết kế thật: xử lý lần lượt spacing, color, icon, copy, typography, layout, chi tiết, hình ảnh và motion (loại bỏ gradient tím, glow thừa, badge/emoji sáo mòn). |

### Dùng chung — Optional Skills (tùy stack dự án mới)

| Tên Skill | Nguồn GitHub | Đường dẫn nguồn trong Repo | Khi nào nên cài thêm |
|---|---|---|---|
| `shadcn` | `https://github.com/shadcn-ui/ui` | `skills/shadcn` | Khi dự án dùng **Tailwind CSS + shadcn/ui** (có file `components.json`). |

### Riêng cho Codex — đề xuất bổ sung, chưa cài trong dự án này

"Riêng cho Codex" nghĩa là **workflow được viết hoặc hướng dẫn rõ cho Codex**, không có nghĩa các agent khác không thể đọc `SKILL.md`. Chỉ cài khi cần; không gộp vào bộ Core dùng chung để tránh chồng nhiều hướng dẫn thiết kế cùng lúc.

| Skill / plugin | Nguồn | Dùng khi nào | Trạng thái |
|---|---|---|---|
| `ui-anti-slop-codex` | `https://github.com/victorbenazzi/ui-anti-slop-codex` | Chỉnh UI hiện có: xác định hướng thiết kế, dùng token nhất quán và kiểm tra ảnh chụp trước khi bàn giao. | Chưa cài |
| `frontend-visualqa` | `https://github.com/yutori-ai/frontend-visualqa` | Kiểm tra trang đã chạy bằng trình duyệt, tìm lỗi hiển thị và tương tác sau khi sửa. | Chưa cài |
| `frontend-app-builder` *(plugin Build Web Apps của OpenAI)* | `https://github.com/openai/plugins/tree/main/plugins/build-web-apps/skills/frontend-app-builder` | Làm màn hình mới hoặc thiết kế lại quy mô lớn: tạo concept hình ảnh, triển khai và so sánh với ảnh giao diện thật. Cần công cụ tạo ảnh và trình duyệt; dùng như plugin, không nằm trong script copy Core Skills. | Chưa cài |

---

## 2. Script cài đặt tự động cho dự án mới

### Cách A: Cài vào dự án hiện tại (Windows PowerShell)

Chạy tại thư mục gốc (root) của dự án mới:

```powershell
$tmp = Join-Path $env:TEMP "agy-fe-skills-tmp"
if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
New-Item -ItemType Directory -Path $tmp | Out-Null

# 1. Shallow clone các repo nguồn
git clone --depth 1 https://github.com/nextlevelbuilder/ui-ux-pro-max-skill.git "$tmp\ui-ux-pro-max"
git clone --depth 1 https://github.com/anthropics/skills.git "$tmp\anthropics-skills"
git clone --depth 1 https://github.com/pbakaus/impeccable.git "$tmp\impeccable"
git clone --depth 1 https://github.com/vercel-labs/agent-skills.git "$tmp\vercel-agent-skills"
git clone --depth 1 https://github.com/DietrichGebert/ponytail.git "$tmp\ponytail"
git clone --depth 1 https://github.com/Seokwoooo/lucian-uxui.git "$tmp\lucian-uxui"
git clone --depth 1 https://github.com/heydamir/unslop.git "$tmp\unslop"

# (Tùy chọn) Bỏ comment dòng dưới nếu dự án dùng shadcn/ui:
# git clone --depth 1 https://github.com/shadcn-ui/ui.git "$tmp\shadcn-ui"

# 2. Copy đúng thư mục skill vào .agents/skills/
$destRoot = Join-Path (Get-Location) ".agents\skills"
New-Item -ItemType Directory -Force -Path $destRoot | Out-Null

$map = @{
  "ui-ux-pro-max"               = "$tmp\ui-ux-pro-max\.claude\skills\ui-ux-pro-max"
  "frontend-design"             = "$tmp\anthropics-skills\skills\frontend-design"
  "impeccable"                  = "$tmp\impeccable\.agents\skills\impeccable"
  "vercel-react-best-practices" = "$tmp\vercel-agent-skills\skills\react-best-practices"
  "web-design-guidelines"       = "$tmp\vercel-agent-skills\skills\web-design-guidelines"
  "vercel-composition-patterns" = "$tmp\vercel-agent-skills\skills\composition-patterns"
  "lucian-uxui"                 = "$tmp\lucian-uxui\skills\lucian-uxui"
  "unslop"                      = "$tmp\unslop\skills\unslop"
  # "shadcn"                    = "$tmp\shadcn-ui\skills\shadcn"
}

foreach ($k in $map.Keys) {
  $target = Join-Path $destRoot $k
  if (Test-Path $target) { Remove-Item -Recurse -Force $target }
  Copy-Item -Recurse -Force $map[$k] $target
}

# Copy toàn bộ bộ 7 skills của ponytail
Get-ChildItem "$tmp\ponytail\skills" -Directory | ForEach-Object {
  $target = Join-Path $destRoot $_.Name
  if (Test-Path $target) { Remove-Item -Recurse -Force $target }
  Copy-Item -Recurse -Force $_.FullName $target
}

# 3. Dọn dẹp thư mục tạm
Remove-Item -Recurse -Force $tmp
```

### Cách B: Cài vào dự án hiện tại (macOS / Linux Bash)

```bash
TMP_DIR="$(mktemp -d)"
git clone --depth 1 https://github.com/nextlevelbuilder/ui-ux-pro-max-skill.git "$TMP_DIR/ui-ux-pro-max"
git clone --depth 1 https://github.com/anthropics/skills.git "$TMP_DIR/anthropics-skills"
git clone --depth 1 https://github.com/pbakaus/impeccable.git "$TMP_DIR/impeccable"
git clone --depth 1 https://github.com/vercel-labs/agent-skills.git "$TMP_DIR/vercel-agent-skills"
git clone --depth 1 https://github.com/DietrichGebert/ponytail.git "$TMP_DIR/ponytail"
git clone --depth 1 https://github.com/Seokwoooo/lucian-uxui.git "$TMP_DIR/lucian-uxui"
git clone --depth 1 https://github.com/heydamir/unslop.git "$TMP_DIR/unslop"

mkdir -p .agents/skills
cp -R "$TMP_DIR/ui-ux-pro-max/.claude/skills/ui-ux-pro-max" ".agents/skills/ui-ux-pro-max"
cp -R "$TMP_DIR/anthropics-skills/skills/frontend-design" ".agents/skills/frontend-design"
cp -R "$TMP_DIR/impeccable/.agents/skills/impeccable" ".agents/skills/impeccable"
cp -R "$TMP_DIR/vercel-agent-skills/skills/react-best-practices" ".agents/skills/vercel-react-best-practices"
cp -R "$TMP_DIR/vercel-agent-skills/skills/web-design-guidelines" ".agents/skills/web-design-guidelines"
cp -R "$TMP_DIR/vercel-agent-skills/skills/composition-patterns" ".agents/skills/vercel-composition-patterns"
cp -R "$TMP_DIR/lucian-uxui/skills/lucian-uxui" ".agents/skills/lucian-uxui"
cp -R "$TMP_DIR/unslop/skills/unslop" ".agents/skills/unslop"
for d in "$TMP_DIR/ponytail/skills"/*/; do
  name="$(basename "$d")"
  cp -R "$d" ".agents/skills/$name"
done

rm -rf "$TMP_DIR"
```

### Cách C: Cài nhanh từng skill qua `npx skills` (hỗ trợ `lucian-uxui`, `unslop`...)

```bash
npx --yes skills add Seokwoooo/lucian-uxui -y
npx --yes skills add heydamir/unslop -y
```

### Cách C2: Cài skill đề xuất riêng cho Codex (chỉ khi cần)

Chạy tại root dự án và chọn **Codex / project scope** nếu CLI hỏi nơi cài. Kiểm tra thư mục đích là `.agents/skills/`; sau khi cài, chạy Verify và báo các mục 1, 2, 4 cần điều chỉnh theo hướng dẫn đầu file. Hai lệnh dưới đây **không thuộc bộ Core**:

```bash
npx --yes skills add victorbenazzi/ui-anti-slop-codex
npx --yes skills add yutori-ai/frontend-visualqa --skill frontend-visualqa
```

`frontend-app-builder` thuộc [plugin Build Web Apps của OpenAI](https://github.com/openai/plugins/tree/main/plugins/build-web-apps); cài qua hệ thống plugin của Codex khi cần workflow tạo concept bằng ảnh. Không copy riêng `SKILL.md` của plugin vào `.agents/skills/` vì workflow còn phụ thuộc công cụ tạo ảnh và trình duyệt.

### Cách D: Cài Global (dùng chung mọi dự án trên máy, không cần cài lại)

Thay đường dẫn đích `.agents/skills` ở trên thành:
- **Antigravity:**
  - Windows: `$HOME\.gemini\config\skills`
  - macOS / Linux: `~/.gemini/config/skills`
- **OpenAI Codex:**
  - Windows: `$HOME\.agents\skills`
  - macOS / Linux: `~/.agents/skills`

---

## 3. Xác minh cài đặt (Verify)

Chạy lệnh sau tại root dự án (PowerShell) để liệt kê các thư mục skill cục bộ và tìm hai trường `name`, `description` trong 15 dòng đầu. Đối chiếu kết quả với các skill đã chọn. Lệnh không kiểm tra cú pháp YAML đầy đủ, skill cá nhân hoặc plugin.

```powershell
Get-ChildItem ".agents\skills" -Directory | ForEach-Object {
  $f = Join-Path $_.FullName "SKILL.md"
  $ok = Test-Path $f
  $head = if ($ok) { (Get-Content $f -TotalCount 15) -join "`n" } else { "" }
  [PSCustomObject]@{
    Skill      = $_.Name
    HasSkillMd = $ok
    HasName    = $head -match "(?m)^name:"
    HasDesc    = $head -match "(?m)^description:"
  }
} | Format-Table -AutoSize

# Kiểm tra script tra cứu của ui-ux-pro-max (yêu cầu Python 3)
python ".agents\skills\ui-ux-pro-max\scripts\search.py" "saas dashboard" --domain style -n 2
```

---

## 4. Hướng dẫn dùng từng Skill trong quá trình làm FE

Antigravity và Codex có thể đọc skill khi phù hợp với yêu cầu; gọi rõ tên skill trong prompt để yêu cầu áp dụng. Với việc thiết kế giao diện, cần mở trang đã chạy, xem ở kích thước desktop và mobile, rồi sửa các lỗi nhìn thấy trước khi kết luận hoàn tất.

### Skill dùng chung

| Tình huống làm FE | Skill nên dùng | Ví dụ câu lệnh / prompt |
|---|---|---|
| Thiết kế màn hình mới, chọn bảng màu, font, layout, chart | `ui-ux-pro-max` + `frontend-design` | *"Dùng skill `ui-ux-pro-max` và `frontend-design` để đề xuất design system và thiết kế lại trang Dashboard."* |
| Chỉnh giao diện hiện có cho gọn, sắc nét, bớt rối mắt | `impeccable` | *"Dùng skill `impeccable` để critique và polish lại bố cục, typography, spacing của màn hình Lịch xử lý câu hỏi."* |
| Kiểm tra accessibility, keyboard, focus, responsive, lỗi UX | `web-design-guidelines` | *"Dùng skill `web-design-guidelines` để audit toàn bộ component trong `frontend/components/`."* |
| Tối ưu tốc độ load, giảm re-render, chuẩn hóa Next.js/React | `vercel-react-best-practices` | *"Dùng skill `vercel-react-best-practices` để review và tối ưu hiệu năng các trang trong `frontend/app/`."* |
| Tái cấu trúc component đang quá nhiều props phức tạp | `vercel-composition-patterns` | *"Dùng skill `vercel-composition-patterns` để refactor component này theo compound pattern."* |
| Code gọn nhất, tránh over-engineering, review/audit repo | `ponytail` / `ponytail-review` / `ponytail-audit` | *"Dùng skill `ponytail` để sửa gọn nhất có thể"* hoặc *"Chạy `ponytail-review` cho commit vừa rồi."* |
| Thêm micro-interaction, hiệu ứng chuyển động & component tương tác sinh động | `lucian-uxui` | *"Dùng skill `lucian-uxui` để tìm và chuyển thể hiệu ứng nút bấm, tab chuyển cảnh hoặc hộp quà tương tác."* |
| Khử cảm giác UI "AI tạo sẵn" (glow thừa, gradient tím, spacing lệch, badge sáo) | `unslop` | *"Dùng skill `unslop` để làm sạch và trau chuốt lại màn hình này cho có chất thiết kế riêng."* |

### Skill đề xuất riêng cho Codex (cài trước khi gọi)

| Tình huống làm FE | Skill nên dùng | Ví dụ câu lệnh / prompt |
|---|---|---|
| Chỉnh dashboard hoặc trang hiện có cho bớt cảm giác AI template | `ui-anti-slop-codex` | *"Dùng `ui-anti-slop-codex` để chỉnh trang Dashboard. Giữ nguyên nghiệp vụ, xác định hướng thiết kế trước khi sửa, mở trang và kiểm tra ảnh ở desktop/mobile sau khi sửa."* |
| Kiểm tra kết quả UI đã chạy | `frontend-visualqa` | *"Dùng `frontend-visualqa` để kiểm tra Dashboard trên trình duyệt; báo và sửa lỗi chữ nhỏ, tràn, bố cục mobile và trạng thái tương tác."* |
| Thiết kế màn hình mới hoặc làm lại toàn diện bằng concept hình ảnh | `frontend-app-builder` *(plugin)* | *"Dùng `frontend-app-builder` tạo concept cho màn hình mới, triển khai theo concept và so ảnh giao diện thật trước khi bàn giao."* |

---

## 5. Mẹo dùng lại cho dự án khác nhanh nhất

1. Copy file `listskill.md` này vào thư mục gốc của dự án mới.
2. Nhắn cho Antigravity hoặc Codex:
   > *"Đọc file `listskill.md` và cài bộ skill FE dùng chung vào dự án này (kèm `shadcn` nếu dự án dùng Tailwind + shadcn)."*
3. Nếu dùng Codex và muốn thêm quy trình kiểm tra giao diện bằng ảnh, cài chọn lọc các skill ở mục **Riêng cho Codex**. Chúng chưa nằm trong script cài bộ dùng chung.
4. Nếu muốn dùng cho **mọi dự án** trên máy, copy các skill dùng chung vào `~/.gemini/config/skills/` (Antigravity) hoặc `~/.agents/skills/` (Codex).
