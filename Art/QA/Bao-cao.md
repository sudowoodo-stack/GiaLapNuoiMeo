# Mực • Báo cáo tám vòng kiểm thử

**Đạt 8/8 vòng.** Cả 15 log đều ghi `MUC routine True`, gồm 9 lượt ở ba vòng đầu, 5 lượt ở năm vòng bổ sung và một lượt chạy lại sau khi sửa tư thế tưới cây. Không thấy lỗi hoặc ngoại lệ trong các log của bản chơi.

[Bản Windows](../../Build/Muc.exe) · [Hướng dẫn](../../README.md) · [22 ảnh và log cuối](R8/full/)

![Sinh hoạt của An và Mực](R8/Compact.jpg)

**Lượt cuối** kiểm tra giờ sau từng hành động. Ngắm Mực ngủ giữ nguyên [07:00](R8/full/Clock.png). Uống cà phê, cho cá ăn và tưới cây đưa đồng hồ đến [07:25](R8/full/ClockAfterWatering.png). Hai ca làm đều kết thúc lúc 18:00. Sau 22 tương tác, An thức dậy lúc 07:00 ngày 3, các việc trong ngày được đặt lại.

Các vòng 1–3 chia ba kịch bản cho ba tác vụ chạy độc lập. Các vòng 4–8 nối các tương tác thành lịch sinh hoạt. Bản Windows x64 chạy ẩn ở 1600 × 900 trên RTX 3060. Kịch bản đặt camera tại các điểm mẫu, kiểm tra vị trí đứng và hướng nhìn, gọi tương tác trong game rồi ghi ảnh và log. Chế độ này bỏ qua dữ liệu lưu của người chơi.

## Năm vòng bổ sung

| Vòng | Bằng chứng | Kết quả và quyết định |
|---|---|---|
| 4 | [Ảnh](R4/Review.jpg) · [Log](R4/full/Player.log) | Ghép bốn việc chăm Mực, thử game, ngủ và đi làm thành một lượt. Kiểm tra thêm [bàn máy](R4/full/Setup.png) và [bể cá](R4/full/Aquarium.png). Chưa có hoạt động trước giờ đi làm. |
| 5 | [Ảnh](R5/Review.jpg) · [Log](R5/full/Player.log) | Thêm cà phê và cho cá ăn trước khi tới văn phòng. Tối chăm mèo, thử game, ăn cơm. 10 tương tác, kết thúc 07:00 ngày 2. Giờ về nhà lệch 5 phút khi đã cho cá ăn sáng. |
| 6 | [Ảnh](R6/Daily.jpg) · [Log](R6/full/Player.log) | Đảo thứ tự cho cá ăn và uống cà phê, làm ở nhà. 9 tương tác, kết thúc 07:00 ngày 2. Tái hiện lỗi giờ tan ca và [bóng còn trên thảm](R6/full/Play.png) khi Mực đã lên giường. |
| 7 | [Ảnh](R7/Review.jpg) · [Log](R7/full/Player.log) | 15 tương tác qua hai ngày. Ngày đầu bỏ cà phê, cho cá ăn tối. Ngày sau làm tại nhà. Cả hai ca kết thúc 18:00. Hết bóng thừa trên thảm. [Tay áo che đĩa cơm](R7/full/Action9.png), đồng hồ trên tường vẫn đứng yên. |
| 8 | [Ảnh](R8/Review.jpg) · [Log](R8/full/Player.log) | 22 tương tác. Ghé nhìn Mực ngủ, tưới cây, đến văn phòng ngày đầu, làm tại nhà ngày sau. Thử game được sau cả hai ca. Tách hai kim đồng hồ, đũa và miếng cơm. [Lượt đầu](R8/Before/Player.log) đạt logic, nhưng [lá che bình, tay xuyên bậu cửa](R8/Before/Action10.png). Đổi hướng rót và ánh sáng rồi chạy lại. |

## Ba vòng đầu

| Vòng | Bằng chứng | Kết quả và quyết định |
|---|---|---|
| 1 | [Ảnh](R1/Review.jpg) · [Mèo](R1/cat/Player.log) · [Dụng cụ](R1/care/Player.log) · [Sinh hoạt](R1/day/Player.log) | 3/3 lượt đạt logic. Cẳng tay bị cụt trong khung, xẻng xuyên thành khay, mặt Mực tối và phố quá sáng. Kéo dài tay áo, đổi góc cầm, thêm đèn hắt và chỉnh phơi sáng. |
| 2 | [Ảnh](R2/Review.jpg) · [Mèo](R2/cat/Player.log) · [Dụng cụ](R2/care/Player.log) · [Sinh hoạt](R2/day/Player.log) | 3/3 lượt đạt. Hết lỗi xuyên khay ở ảnh kiểm tra. Ngón tay còn cách trán mèo, cổ tay sát mép trên. Chuyển điểm vuốt sang hệ tọa độ đầu mèo, đổi góc dụng cụ và mở rộng trường nhìn. |
| 3 | [Ảnh](R3/Review.jpg) · [Mèo](R3/cat/Player.log) · [Dụng cụ](R3/care/Player.log) · [Sinh hoạt](R3/day/Player.log) | 3/3 lượt đạt. Tay chạm giữa hai tai. Log nhận 11 cá, 7 quạt, 18 âm thanh. [Góc máy](R3/day/Setup.png) cho thấy màn dọc khuất loa. Mặt nước bể khó thấy, dòng nước rót thẳng và tối. |

## Phạm vi kiểm tra

HDRP nhận DLSS trên RTX 3060. Chiều rộng kết xuất là 1068 px trên đầu ra 1600 px. Tắt DLSS trả về 1600 px với TAA. Bộ kiểm tra đếm đủ 11 cá, 7 quạt và 18 âm thanh.

Đối chiếu vùng va chạm trong `Assets/Home.cs` trên lưới 5 cm cho thấy có đường đi từ cửa đến phạm vi tương tác của cả 6 mục tiêu buổi sáng và 8 mục tiêu buổi tối. Phép tính này chỉ kiểm tra khoảng cách trên sàn.

Chưa đo FPS khi chơi bình thường, chưa kiểm tra thủ công chuột và bàn phím, tải lại bản lưu qua hai phiên hoặc cân bằng âm thanh trên loa. Các nhận xét về giao cắt chỉ áp dụng cho góc và thời điểm đã ghi hình.

Lệnh chạy lại từ thư mục dự án trên PowerShell là `& ./Art/QA/Play.ps1 -Round 8 -Case full`. Lượt mới sẽ ghi đè ảnh và log trong `R8/full`.

## Đề xuất cho lần nâng cấp tiếp theo

- [Tưới cây](R8/full/Action10.png) đã thấy vòi và dòng nước, tay áo tránh bậu cửa. Lá vẫn che một phần bàn tay. Có thể cho lá nghiêng theo chuyển động khi đưa bình vào tán.
- [Ăn cơm](R8/full/Action9.png) đã nhìn rõ đũa và đĩa. Tư thế hiện dùng chung với tay nắm dụng cụ. Tách chuyển động ngón trỏ và ngón giữa để điều khiển chiếc đũa phía trên.
- Mực đang đổi giữa hai tư thế khi chuyển buổi. Ưu tiên thêm cảnh mèo tự đi từ giường tới thảm và tới bát ăn. Đo thời gian mỗi khung hình trên bản chơi thường trước khi tăng thêm độ chi tiết của lông.

