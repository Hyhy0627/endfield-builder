# Mẫu yêu cầu chức năng, câu hỏi và báo cáo

<a id="yeu-cau"></a>

## Mẫu yêu cầu chức năng (người phụ trách điền)

```text
YÊU CẦU CHỨC NĂNG

Mã backlog, FR/US hoặc tên yêu cầu ngoài backlog:          ______________________   [bắt buộc]
Tên chức năng:                ______________________   [bắt buộc]
Mục tiêu (1-2 câu):           ______________________   [bắt buộc]

Được phép tạo/sửa (đường dẫn hoặc thư mục):
  - ______________________________________________   [bắt buộc]
Không được động tới:
  - ______________________________________________

Đầu vào / đầu ra mong muốn (ví dụ request, response):
  ______________________________________________

Quyết định đã chốt (phải theo, không đổi):
  - ______________________________________________

Tiêu chí hoàn thành (kiểm chứng được):
  [ ] ______________________________________________   [bắt buộc, ít nhất 1]
  [ ] ______________________________________________

Ngoài phạm vi (không làm):
  - ______________________________________________

Phụ thuộc đã có sẵn (file, bảng, API):
  - ______________________________________________
```

<a id="cau-hoi"></a>

## Mẫu câu hỏi trước khi làm

```text
CÂU HỎI TRƯỚC KHI LÀM

Chức năng: <mã + tên>

Câu 1: <nội dung>
  A) <phương án>  -> hệ quả: ...
  B) <phương án>  -> hệ quả: ...
  Khuyến nghị (nếu có): ...

Trong khi chờ trả lời tôi sẽ KHÔNG tạo hay sửa file nào.
```

<a id="bao-cao"></a>

## Mẫu báo cáo hoàn thành

```text
BÁO CÁO HOÀN THÀNH

Chức năng: <mã + tên>
Trạng thái: [ ] Hoàn thành  [ ] Hoàn thành một phần  [ ] Bị chặn

File đã tạo (đường dẫn đầy đủ và lý do chọn thư mục):
  - ...
File đã sửa, di chuyển hoặc xóa (đường dẫn đầy đủ, ghi cả nơi cũ và mới):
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

Git:
  - Nhánh và commit hiện tại: ...
  - Commit của công việc: <mã hoặc lý do chưa commit>
  - Push: <kết quả hoặc lý do chưa push>
  - Nếu đã push: <mã xác minh trên origin/develop>
```
