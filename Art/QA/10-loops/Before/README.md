# Mực • Một ngày cùng An và Linh

Mở `Build/Muc.exe` trên Windows x64 hoặc chạy `Assets/Home.unity` trong Unity 6000.3.29f1. Giữ nguyên các tệp cạnh Muc.exe.

Chọn **Nguyễn An** (lập trình viên) hoặc **Trần Linh** (họa sĩ 3D) tại màn hình đầu hoặc trong menu Esc. Mỗi người có model, chiều cao, tay áo và nhật ký riêng. Cả hai cùng chăm mèo Mực trong căn phòng 5 × 6 m. Lựa chọn được lưu trên máy.

[Mực theo bốn ảnh](Art/Studio/Muc.blend) · [Cảnh An, Linh và Mực](Art/Studio/An_Linh_Muc.blend) · [Kiểm tra vòng 15](Art/QA/R15/Kiem-tra.md) · [Vòng 9–14](Art/QA/Sinh-hoat.md) · [Tám vòng trước](Art/QA/Bao-cao.md)

## Hai người cùng chơi

1. Hai máy dùng cùng phiên bản Windows. Mỗi người chọn nhân vật. Chủ phòng bấm **Tạo phòng** rồi gửi riêng IPv4 và mã phòng cho người kia.
2. Khách điền **IP chủ phòng** và **Mã phòng** rồi bấm **Vào phòng**. Cùng mạng nội bộ thì dùng địa chỉ LAN hiển thị trên máy chủ. Qua Internet, ưu tiên VPN riêng và dùng địa chỉ IPv4 của máy chủ trên VPN. Có thể dùng IPv4 công cộng nếu máy chủ đã cấu hình chuyển tiếp TCP 27841. Game không tự thay đổi bộ định tuyến hoặc tường lửa.
3. Hai người di chuyển, quan sát độc lập và thay phiên tương tác. Đi phố, chuyển ca, đi ngủ, ngân sách và việc chăm Mực dùng chung. Chủ phòng lưu tiến độ. Esc và Tab không dừng thời gian khi đã kết nối.
4. Nhấn **Esc** để rời hoặc đóng phòng. Khi khách rời, bản lưu chơi riêng của khách được nạp lại. Nếu kết nối lỗi, chủ phòng tạo phòng và gửi mã mới.

Mỗi phòng nhận một khách. Mã mới gồm 32 ký tự hex. Kết nối trực tiếp xác thực bằng HMAC-SHA256. Nội dung truyền không mã hóa, chỉ chia sẻ mã với người tin cậy. Chưa có máy chủ trung chuyển.

## Sinh hoạt hằng ngày

1. **07:00** — Lại gần giường, nhìn Mực cuộn tròn trên chăn rồi nhấn E để nghe tiếng rừ rừ. Mực tự thức sau 25 giây hoặc khi được gọi bằng F. Có thể uống cà phê ở bếp, cho cá ăn bên cạnh giường và tưới chậu cây bên cửa sổ.
2. **Ca làm** — Nhìn vào cửa ra vào để đến văn phòng hoặc bàn phím để làm tại nhà. Game tua nhanh đến 18:00. Đồng hồ trên tường chỉ giờ trong game. Màn hình dọc đổi từ lịch làm việc sang lịch tối.
3. **Tan ca** — Mực tự đi quanh phòng. Nhấn F để gọi, đợi Mực ngồi xuống rồi nhìn vào mèo. Nhấn E để vuốt hoặc Q để chạm chân. Đổ hạt, thay nước và dọn khay cát cạnh cửa theo thứ tự tùy thích.
4. **Buổi tối** — Ăn cơm ở bếp hoặc thử game riêng trên PC sau cả hai kiểu ca làm. Khi đủ bốn việc chăm Mực, nhìn vào giường rồi nhấn E để ngủ đến 07:00 hôm sau.

Chạm công tắc cạnh cửa, đèn đầu giường, đèn bàn hoặc mép từng bên rèm để thay đổi ánh sáng. Thời gian thay đổi theo hành động. Game tự lưu ngày, các việc đã làm và các món đã mua. Khi mở lại, An bắt đầu trong phòng.

## Đi dạo và mua sắm

Đến gần cửa và nhấn **Q** để ra phố. Buổi sáng, phím E ở cửa vẫn đưa An đến văn phòng. Sau giờ làm, E và Q ở cửa đều mở chuyến đi dạo.

Ngân sách mỗi ngày là 100.000 đ. Đến quầy dưới mái hiên sọc, nhìn gói hạt cá hồi 65.000 đ hoặc cam 32.000 đ rồi nhấn E. Gói hạt xuất hiện cạnh bát khi về nhà. Vẫn có sẵn thức ăn nếu chưa đi mua.

Qua phía công viên để cho cá koi ăn hoặc ngồi nghỉ trên ghế gỗ. Nếu đã mua cam, An sẽ ăn cam trên ghế. Nhìn vào cửa sảnh **An Bình** đối diện tiệm rồi nhấn E. Thang máy nối sảnh tầng 1 với căn hộ tầng 5.

| Phím | Tác dụng |
|---|---|
| WASD, chuột | Di chuyển và nhìn quanh |
| E hoặc chuột trái | Tương tác |
| F | Đánh thức hoặc gọi Mực trong phòng |
| Q | Chạm chân Mực đang ngồi hoặc ra phố khi nhìn cửa |
| Giữ C | Cúi xuống |
| F2 | DLSS Quality trên GPU hỗ trợ hoặc TAA gốc |
| H | Ẩn hoặc hiện giao diện |
| Tab | Xem nhật ký của nhân vật đang chọn |
| Esc | Đổi nhân vật, quản lý phòng hoặc thoát |

## Nguồn

- Mực được chỉnh từ các bản gốc `Art/Cat/Walk.fbx`, `Art/Cat/Blink.fbx` và `Art/Nap/Nap.fbx` theo bốn ảnh `1.jpeg` đến `4.jpeg`. Bản Blender dùng Hair Curves. Unity dùng lông dạng dải theo hai mức chi tiết và chuyển động riêng của game. Tạo lại FBX trong `Art/Studio/Game` bằng `blender -b -P Art/Studio/game_cat.py -P Art/Cat/lod.py -- --stage`.
- Trong Blender 5.3, mở `Art/Studio/Muc.blend`, chọn `Muc_Rig` và mở NLA Editor. Chỉ bật một track tại một thời điểm. Ở 30 FPS, Idle dùng khung 1–120, Walk 1–36, Sit 1–90, Stretch 1–100, Pounce 1–75. Tắt các track để tự chỉnh chín thuộc tính `Expr_*` trên rig. Hai người trong bản studio dùng MPFB 2.0.18, độc lập với model chuyển động trong Unity.

- `Art` chứa model Blender 5.3 và script tạo hình. `Art/report.py` tạo chân dung trong nhật ký và màn hình thử game từ ảnh có sẵn. `Art/screens.py` tạo hình nền và hai lịch. 18 âm thanh trong `Assets/Sound` do ElevenLabs Sound Effects v2 tạo, chạy ngoại tuyến.
- [Chân dung hư cấu](Art/An/An.png) của An do gpt-image-2.5-sunburst tạo qua I2 Gateway theo [mô tả](Art/An/prompt.txt). Ngoại hình do nhóm thiết kế lựa chọn.
- Khu phố gồm các model trong `Art/Street`, `Art/Shop` và `Art/Park`. Ánh sáng bầu trời và hậu cảnh ngoài cửa sổ dùng [Sunset JHB Central](https://polyhaven.com/a/sunset_jhbcentral) của Poly Haven, giấy phép CC0. Các bề mặt mới dùng [pavement 02](https://polyhaven.com/a/pavement_02), [painted plaster wall](https://polyhaven.com/a/painted_plaster_wall) và [weathered brown planks](https://polyhaven.com/a/weathered_brown_planks).
- Bề mặt [white oak veneer](https://polyhaven.com/a/white_oak_veneer), [oak veneer 01](https://polyhaven.com/a/oak_veneer_01), [rough linen](https://polyhaven.com/a/rough_linen) và [white plaster 02](https://polyhaven.com/a/white_plaster_02) từ Poly Haven theo [CC0](https://polyhaven.com/license).
- `Assets/Home.cs` xử lý tương tác. `Apartment.Build` dựng lại scene, ghi đè chỉnh sửa thủ công trong Home.unity rồi tạo bản Windows.
- Kiểm tra bản Windows từ thư mục gốc bằng PowerShell với `& ./Art/QA/Play.ps1 -Round 15 -Case full`. Lượt chạy ẩn ghi đè ảnh và log kiểm tra tại `Art/QA/R15/full`, bỏ qua dữ liệu lưu cá nhân.
- Kiểm tra hai tiến trình bằng `& ./Art/QA/Coop.ps1`. Bài thử chỉ nghe trên 127.0.0.1, cổng 28741. Ảnh và log ở `Art/QA/Coop`. Model nhân vật và ảnh lựa chọn dựng bằng `Art/People/people.py` trong Blender, nhật ký Linh dùng `Art/People/journal.py`.
