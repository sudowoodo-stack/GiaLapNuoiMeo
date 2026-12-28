# Mực • Kiểm thử sinh hoạt trong nhà và ngoài phố

**6/6 vòng đạt.** Bản Windows x64, Unity 6000.3.29f1, HDRP và RTX 3060 ghi nhận 57 thao tác chính, 174 ảnh PNG. Cả sáu log kết thúc bằng `MUC routine True`, không có ngoại lệ, lỗi shader hoặc kiểm tra thất bại. [Ảnh vòng cuối](R14/Review.jpg) · [Video chuyển động vòng 13](Muc-chuyen-dong.mp4) · [Cách chơi](../../README.md)

| Vòng | Phát hiện khi chơi | Điều chỉnh |
|---|---|---|
| [9](R9/full/Player.log) | [Mặt Mực, bờm và khay cát](R9/Review.jpg) chi tiết hơn. Từng hạt còn rơi rời rạc, thức ăn trong bát xuất hiện cùng lúc. | Tạo quỹ đạo hạt, mặt nước biến dạng, xẻng sàng và thùng đựng cát. |
| [10](R10/full/Player.log) | [Ảnh lúc rót và xúc](R10/Review.jpg) cho thấy dòng nước có gợn, hạt có độ nảy. [Tay xuyên khay, bình trống](R10/Review.md). | Tách góc cổ tay khỏi xẻng. Tạo mặt nước trong bình theo độ nghiêng. |
| [11](R11/full/Player.log) | [Gọi Mực, chạm chân và ra phố](R11/Review.jpg). Mua hạt và cam còn 3.000 đ. Mặt mèo tối khi rời thảm. Tay vẫn cắt mép khay lúc đào. | Chỉnh đèn hắt theo vị trí Mực, góc cổ tay và độ dốc khi xúc. Giảm hạt xuống 13,6 mm và giữ kích cỡ trong suốt lúc rơi. |
| [12](R12/full/Player.log) | [Ba đèn, hai rèm, bát ăn](R12/Review.jpg) hoạt động. Khi đảo thứ tự mua sắm, số dư vẫn đúng. Phát hiện qua mã khả năng Mực ghé bát nước còn trống. | Kiểm tra từng bát trước khi chọn đích. Thêm bóng tiếp xúc, đặt chân theo độ cao thảm và sàn. Chỉnh thao tác ăn cam trên ghế. |
| [13](R13/full/Player.log) | [Mực cúi ăn rồi uống, An ăn múi cam trên ghế](R13/Review.jpg). Mực có thể đứng khựng khi rót. Góc chạm chân cạnh bát hướng vào đồ đạc. | Khi người chơi rót, Mực bước sang bên. Quay về phía người chơi trước khi chạm chân. Thêm gợn nước lúc uống. Phân bố lại 280 cụm lông để phủ gáy. |
| [14](R14/full/Player.log) | [Hai ngày sinh hoạt](R14/Review.jpg), đủ 22 thao tác, kết thúc 07:00 ngày 3. Có ca văn phòng và ca làm tại nhà. Mực ăn, uống cả hai ngày. | [Chạm chân cạnh bát](R14/full/BowlPaw.png) có góc nhìn thoáng. Ngày 2, khi An rót nước giữa bữa, Mực nhường chỗ ở x = −1,01 m, z = −0,22 m. Bổ sung kiểm tra hồi quy cho hai trường hợp. |

## Chơi hai người

[An](Coop/An.log) và [Linh](Coop/Linh.log) chạy trong hai tiến trình Windows trên cùng máy, kết nối TCP qua 127.0.0.1. [Góc nhìn của An](Coop/AnPeer.png) và [góc nhìn của Linh](Coop/LinhPeer.png) cho thấy hai model khác nhau. Khi [Linh đổ hạt](Coop/LinhFeed.png), chủ phòng từ chối yêu cầu rót trùng thời điểm. Sau đó An rót nước, Linh tắt đèn trần, cả hai ra phố. Mua riêng cam tốn 32.000 đ. Cả hai ghi nhận 68.000 đ khi về nhà.

[Linh gọi Mực](Coop/AnTogether.png) từ máy khách. Cả hai tiến trình xác nhận Mực đã đến. Khi ngắt kết nối giữa lúc thao tác với đèn đầu giường, phía khách hủy thao tác và phía chủ hoàn thành. Mã lưu tiến độ bị vô hiệu trong kiểm thử nên kết quả này chỉ xác nhận trạng thái trong bộ nhớ.

[Ảnh hai góc nhìn](Coop/Review.jpg) cho thấy Linh cúi đổ hạt. Bản đầu gót chân nhấc cao theo cẳng chân. Bản cuối tách giày thành hai bộ phận riêng trong Blender và thêm bóng tiếp xúc. Đã chạy lại bài thử co-op và [kiểm tra vuốt Mực khi chơi một mình](R14/cat/Player.log) sau thay đổi này. Kết quả bổ sung được tính riêng với sáu vòng chính.

Chủ phòng quyết định trạng thái chung. Hai người đi lại độc lập và thực hiện tương tác lần lượt. Chuyển ca, ngủ và chuyển khu vực áp dụng cho cả hai. Thử lại bằng `& ./Art/QA/Coop.ps1` từ thư mục dự án. Bài thử không ghi vào bản lưu cá nhân.

## Cách đọc kết quả

Kịch bản di chuyển camera đến các điểm mẫu, rồi dùng cùng hàm tương tác với người chơi. Ảnh lấy từ camera 3D, không gồm giao diện. Dữ liệu cá nhân được bỏ qua. Vòng 12 và 14 chạy nhanh 1,6 lần trong kiểm thử. Vòng 13 ghi theo bước thời gian cố định 24 khung hình/giây. Video 37,25 giây ghép từ 894 khung hình 1600 × 900, không âm thanh. Bản chơi bình thường chạy tốc độ gốc.

DLSS dùng 1068 px chiều ngang cho đầu ra 1600 px. TAA ở độ phân giải gốc dùng 1600 px. Chưa đo FPS thực tế, kiểm thủ công chuột và phím, thử qua hai mạng Internet hay xác nhận nạp lại bản lưu qua hai lần mở game.

## Ưu tiên tiếp theo

1. Làm mượt đoạn chuyển giữa ba model đi, ngồi và ngủ của Mực. Thử thêm trường hợp hai người cùng đứng sát chân mèo.
2. Tăng độ tự nhiên của khuôn mặt An và Linh, bổ sung chuyển động mắt, nếp vải và khớp tay bám chính xác vào dụng cụ khi quan sát người kia.
3. Đo thời gian từng khung hình trong lúc Mực đi ngang bể cá. Kiểm tra độ trễ, kết nối lại và đồng bộ khi hai máy ở hai mạng khác nhau.
