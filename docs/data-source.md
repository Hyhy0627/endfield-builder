# Nguồn dữ liệu Arknights: Endfield

**Phase 1 · Xác minh nguồn cho FR-08 / US-07 và NFR-07 (Mục 1.2)**

Ngày kiểm tra theo máy dự án **2026-12-21**. Phạm vi gồm bản quốc tế, tài liệu tiếng Anh của Gryphline và SKPORT, theo [đặc tả v3.0, mục 2.1](endfield_ai_team_builder_v3.md#du-lieu).

**Trạng thái quyết định D1:** **Đã chốt ngày 2026-12-21 bởi người phụ trách.**

## 1. Quyết định đã chốt cho MVP (D1)

**Chốt D1 (2026-12-21): MVP dùng dữ liệu mẫu (`data/seed/` với `is_sample = true`); nguồn chính thức chỉ để đối chiếu và dẫn nguồn; chưa nhập catalog thật hay đồng bộ tài khoản.** Đã xác minh được giao diện tra cứu nhân vật, WIKI và công cụ xem dữ liệu game. Chưa tìm thấy tài liệu API công khai dành cho bên thứ ba hoặc giấy phép cho phép dự án thu thập và phát hành lại một bộ dữ liệu từ các trang này. Adapter nguồn chính thức tiếp tục ở trạng thái chưa triển khai có chủ đích.

| Nhóm dữ liệu | Đã xác minh | Còn thiếu và cách xử lý |
|---|---|---|
| Nhân vật | Trang Operators có bộ lọc nghề và nguyên tố | Chưa xác minh bộ mã định danh ổn định, chỉ số theo cấp hoặc lịch sử đầy đủ. Chỉ đối chiếu thủ công. |
| Kỹ năng và hiệu ứng | WIKI được nhà phát hành dẫn liên kết | Chưa xác minh dữ liệu có cấu trúc về điều kiện, thời lượng, chi phí và tương tác. Không tự suy ra thẻ `provides` hoặc `requires` từ tên kỹ năng. |
| Vũ khí, vật phẩm và trang bị | Thông báo cập nhật WIKI nêu vũ khí và việc bổ sung dần các mục trang bị | Chưa kiểm chứng độ đầy đủ theo phiên bản hoặc quyền sao chép mô tả, ảnh và chỉ số. |
| Phiên bản | Thông báo Game Tools mô tả nội dung cập nhật theo phiên bản | Chưa có bản xuất dữ liệu lịch sử đã xác minh. Không dùng ngày đăng tin hoặc ngày kiểm tra thay cho mã phiên bản. |
| Roster cá nhân | Có Game Data và các gợi ý cá nhân hóa trong hệ sinh thái chính thức | Chưa xác minh được cơ chế ủy quyền đọc roster cho ứng dụng bên ngoài. Người chơi tự khai báo nhân vật trong ứng dụng. |

## 2. Sổ xác minh nguồn

Các mã ĐK dẫn tới căn cứ ở mục 3. “Chờ” nghĩa là chưa đủ căn cứ đưa dữ liệu vào hệ thống. Quyết định áp dụng cho dự án này, không kết luận rằng nhà phát hành không có API riêng hoặc chương trình đối tác.

| Tên, URL | Ngày kiểm tra | Loại nguồn | Tài liệu developer | Điều khoản liên quan | Phạm vi | Quyết định và lý do |
|---|---|---|---|---|---|---|
| [Operators](https://endfield.gryphline.com/en-us/operator) | 2026-12-21 | Chính thức · Gryphline | Chưa tìm thấy | ĐK1, ĐK3 | Catalog nhân vật | Dùng để đối chiếu tên và bộ lọc. Chờ quyền nhập lại dữ liệu. |
| [Updates to Map Tools, Game Data, and More](https://endfield.gryphline.com/en-us/news/4485) | 2026-12-21 | Chính thức · Gryphline | Thông báo cho người chơi | ĐK1 | Cập nhật WIKI, Game Data, Team Picks và Build Guide | Dùng để xác nhận các công cụ và đường dẫn. Gợi ý do cộng đồng chia sẻ chưa phải căn cứ chấm điểm. |
| [Endfield WIKI](https://wiki.skport.com/endfield?header=0) | 2026-12-21 | Chính thức · SKPORT | Chưa tìm thấy | ĐK2, ĐK3 | Catalog, vũ khí, trang bị | Chờ nhập. Xác minh phạm vi qua thông báo của Gryphline, chưa kiểm tra toàn bộ từng mục trong WIKI. |
| [Game Data / Protocol Terminal](https://game.skport.com/endfield/game-data?header=0&hg_link_campaign=tools&hg_media=skport) | 2026-12-21 | Chính thức · SKPORT | Chưa tìm thấy tài liệu cấp quyền cho ứng dụng ngoài | ĐK2, ĐK4 | Dữ liệu cá nhân và lịch sử chiến đấu | Loại khỏi luồng đồng bộ MVP. Chỉ kiểm tra trang đích được dẫn từ thông báo, không đăng nhập. |
| [Gryphline](https://endfield.gryphline.com/en-us) và [SKPORT](https://www.skport.com/) | 2026-12-21 | Cổng chính thức | Chưa tìm thấy tài liệu API công khai phù hợp | ĐK1, ĐK2 | API catalog và roster | Chờ tài liệu hoặc xác nhận chính thức về quyền truy cập và sử dụng. |

**Cách kiểm tra API.** Tìm trên các miền `gryphline.com` và `skport.com` với từ khóa `Endfield` kết hợp `developer API`, `public API`, `Open API` và `OAuth`. Đối chiếu các liên kết công cụ trong thông báo của nhà phát hành. Chưa tìm thấy hướng dẫn đăng ký ứng dụng, phạm vi cấp quyền đọc roster hay hợp đồng dữ liệu cho catalog. Kết quả chỉ phản ánh tài liệu công khai tìm được trong lần kiểm tra này.

## 3. Căn cứ về quyền sử dụng

Các trích đoạn dưới đây được kiểm tra cùng ngày với bảng nguồn. Khi phát hành ở khu vực khác, cần kiểm tra lại văn bản áp dụng cho khu vực đó.

- **ĐK1 — [Game Terms of Service](https://endfield.gryphline.com/en-us/protocol/terms_of_service)**, cập nhật 2026-09-02. Mục 4(a)(iii)(C) nêu “unauthorized collection of data from the Services”. Điểm (D) cùng mục đề cập sao chép và nhân bản dịch vụ. Dự án chưa có căn cứ để thu thập tự động. Đã đối chiếu nội dung được lập chỉ mục từ URL chính thức vì trang mở trực tiếp không trả văn bản trong công cụ tra cứu.
- **ĐK2 — [SKPORT Community Terms of Service](https://assets.skport.com/protocols/en/agreement.html?i18n_lang=en&theme=dark)**, cập nhật 2025-12-25. Mục 6(a) giới hạn giấy phép ở “solely for your personal entertainment purposes”. Mục 7(b)–(d) và 7(f) hạn chế chương trình thu thập không được phép, tự động hóa, sao chép, phân phối và khai thác dữ liệu. Chưa có bằng chứng cho phép xuất lại WIKI hoặc dữ liệu tài khoản qua ứng dụng này.
- **ĐK3 — [Fan Content and Streaming Guidelines](https://endfield.gryphline.com/en-us/news/4497)**, mục 1, 2 và 4. Hướng dẫn cho phép một số hoạt động sáng tạo phi lợi nhuận có điều kiện, đồng thời hạn chế nội dung gây nhầm lẫn với sản phẩm chính thức hoặc sao chép tài liệu gốc thiếu tính sáng tạo. Chưa xác minh hướng dẫn này cho phép phát hành lại catalog trong Team Builder. Dùng hình thay thế khi chưa rõ quyền.
- **ĐK4 — [Security Risk Warning for Using Unofficial Tools](https://endfield.gryphline.com/en-us/news/7026)**, điểm 1–3. Nhà phát hành cảnh báo rủi ro đăng nhập qua công cụ bên ngoài chưa được xác nhận. Không yêu cầu tài khoản game, mật khẩu, cookie hoặc token.

## 4. Điều kiện để chuyển sang dữ liệu thật

1. **Trong thời gian chờ**, dùng dữ liệu giả lập trong `data/seed/` thuộc phiên bản có `game_versions.is_sample = true`. Hiển thị nhãn mẫu, giữ riêng với dữ liệu thật. Adapter chính thức tiếp tục ở trạng thái chưa triển khai.
2. **Trước khi nhập**, ghi URL gốc, ngày lấy, phiên bản game, trường được dùng và bằng chứng cho phép lưu, biến đổi, hiển thị hoặc phân phối theo đúng phạm vi dự kiến. Nhập thủ công vẫn cần kiểm tra quyền. Chỉ đưa lô đã xác minh và siêu dữ liệu tương ứng vào `data/imports/`.
3. **Trước khi đồng bộ**, cần có tài liệu tích hợp chính thức, quyền dành cho ứng dụng bên thứ ba và cơ chế người chơi chủ động cấp quyền nếu liên quan tới roster. Không suy đoán endpoint từ giao diện người chơi.
4. **Khi có bằng chứng mới**, cập nhật từng dòng trong sổ xác minh, ghi ngày, căn cứ và quyết định mới. Nếu cần làm rõ, kênh liên hệ ghi trong ĐK1 là `support@gryphline.com` và trong ĐK2 là `skport@gryphline.com`. Chưa gửi yêu cầu cho nhà phát hành.
