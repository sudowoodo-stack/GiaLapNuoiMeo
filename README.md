# Mực • Một ngày cùng An và Linh

[Đại tu lối chơi · Vòng 1](Art/QA/Rework/Loop1/Bao-cao.md) · [Báo cáo Loop 2–10](Art/QA/Rework/Loop2-10/Bao-cao.md) · [Báo cáo đóng gói RC](Art/QA/Rework/Loop2-10/Bao-cao-release.md) · [Bản Windows hiện tại](Build/Muc.exe) · [Gói release candidate](Builds/Muc-ReleaseCandidate-Win64.zip)

[Báo cáo 10 vòng nâng cấp trước](Art/QA/10-loops/Bao-cao.md) · [Manifest release](Art/QA/ReleaseManifest.json) · [Phiếu playtest 5 người](PLAYTEST.md) · [ZIP phiên bản cũ](Builds/Muc-Hai-nguoi-Win64.zip)

[Kế hoạch nâng cấp 10 loop tiếp theo](Art/QA/Upgrade/10-Loop-Roadmap.md) · [Báo cáo tích hợp Loop 10](Art/QA/Upgrade/Loop10-Integration.md)

[Báo cáo giai đoạn 2 · vòng 11–20](Art/QA/11-20/Bao-cao.md)

Mở `Build/Muc.exe` trên Windows x64 hoặc chạy `Assets/Home.unity` trong Unity 6000.6.10f1, HDRP 17.6.0. Giữ nguyên các tệp cạnh Muc.exe.

Chọn **Nguyễn An** (lập trình viên) hoặc **Trần Linh** (họa sĩ 3D) tại màn hình đầu hoặc trong menu Esc. Mỗi người có model, chiều cao, tay áo và nhật ký riêng. Cả hai cùng chăm mèo Mực trong căn phòng 5 × 6 m. Lựa chọn được lưu trên máy.

[Mực theo bốn ảnh](Art/Studio/Muc.blend) · [Cảnh An, Linh và Mực](Art/Studio/An_Linh_Muc.blend) · [Kiểm tra vòng 15](Art/QA/R15/Kiem-tra.md) · [Vòng 9–14](Art/QA/Sinh-hoat.md) · [Tám vòng trước](Art/QA/Bao-cao.md)

## Hai người cùng chơi

1. Hai máy dùng cùng phiên bản Windows. Mỗi người chọn nhân vật. Chủ phòng bấm **Tạo phòng** rồi gửi riêng IPv4 và mã phòng cho người kia.
2. Khách điền **IP chủ phòng** và **Mã phòng** rồi bấm **Vào phòng**. Cùng mạng nội bộ thì dùng địa chỉ LAN hiển thị trên máy chủ. Qua Internet, ưu tiên VPN riêng và dùng địa chỉ IPv4 của máy chủ trên VPN. Có thể dùng IPv4 công cộng nếu máy chủ đã cấu hình chuyển tiếp TCP 27841. Game không tự thay đổi bộ định tuyến hoặc tường lửa.
3. Hai người di chuyển, quan sát độc lập và thay phiên tương tác. Đi phố, chuyển ca, đi ngủ, ngân sách và việc chăm Mực dùng chung. Chủ phòng lưu tiến độ. Esc và Tab không dừng thời gian khi đã kết nối.
4. Nhấn **Esc** để rời hoặc đóng phòng. Khi khách rời, bản lưu chơi riêng của khách được nạp lại. Nếu kết nối lỗi, chủ phòng tạo phòng và gửi mã mới.

Mỗi phòng nhận một khách. Mã mới gồm 32 ký tự hex. Kết nối trực tiếp xác thực bằng HMAC-SHA256. Nội dung truyền không mã hóa, chỉ chia sẻ mã với người tin cậy. Chưa có máy chủ trung chuyển.

## Sinh hoạt hằng ngày

1. **07:00** — Lại gần giường, nhìn Mực cuộn tròn trên chăn rồi nhấn E để nghe tiếng rừ rừ. Ngắm Mực ngủ dùng một lượt nghỉ. Mực thường thức sau 25 giây, sớm hơn khi đói hoặc muộn hơn nếu thích ngủ nướng. Nhấn F để gọi. Cà phê, cho cá ăn và tưới cây đều tùy chọn.
2. **Ca làm** — Nhìn vào cửa ra vào để đến văn phòng hoặc bàn phím để làm tại nhà. Game tua nhanh đến 18:00. Đồng hồ trên tường chỉ giờ trong game. Màn hình dọc đổi từ lịch làm việc sang lịch tối.
3. **Tan ca** — Mực tự đi quanh phòng. Nhấn F để gọi, đợi Mực ngồi xuống rồi nhìn vào mèo. Nhấn E để vuốt hoặc Q để chạm chân. Đổ hạt, thay nước và dọn khay cát cạnh cửa theo thứ tự tùy thích.
4. **Ngủ bất cứ lúc nào** — Nhấn **R**, đọc cảnh báo rồi nhấn **R** lần nữa trong 5 giây để sang 07:00 hôm sau. Bạn có thể bỏ qua cả ca làm. Bữa ăn, nước, khay cát và thời gian ở bên nhau ảnh hưởng đến thể trạng và việc Mực muốn làm khi thức dậy.

**Tab** mở sáu ý định và hiển thị số lượt còn lại. An ủi, Chơi và Ăn chỉ trừ lượt khi thực hiện hành động. Khám phá, Nghỉ và Để Mực tự quyết bắt đầu ngay khi chọn. Mỗi ngày mới sẽ có đủ lượt.

| Ý định | Phút mỗi lượt | Lượt mỗi ngày | Cách thực hiện |
|---|---:|---:|---|
| An ủi | 8 | 4 | Vuốt ve, chạm chân hoặc lau lông |
| Chơi | 12 | 6 | Ném bóng hoặc thả chuột vải |
| Khám phá | 20 | 3 | Ngắm cá hoặc đến cửa sổ cùng Mực |
| Ăn | 5 | 4 | Đổ một phần vào bát trống, chờ Mực tự ăn |
| Nghỉ | 25 | 2 | Nghỉ cùng Mực hoặc ngắm Mực ngủ |
| Để Mực tự quyết | 15 | 4 | Nhấn V để Mực tự chọn theo nhu cầu |

Chạm công tắc cạnh cửa, đèn đầu giường, đèn bàn hoặc mép từng bên rèm để thay đổi ánh sáng. Thời gian thay đổi theo hành động. Khi mở lại, bạn bắt đầu trong phòng.

## Chăm Mực

Khi Mực ngồi yên, nhìn vào mèo rồi nhấn **B** để lau lông hoặc **T** để chơi bóng. Khi Mực quá mệt hoặc quá đói, hãy để mèo nghỉ hoặc ăn trước. Có thể đổ hạt vào bát trống cả sáng lẫn tối. Hạt thường miễn phí. Mực chỉ no sau khi ăn. Nếu còn một phần trong bát khi bạn đi ngủ, Mực sẽ ăn trong đêm.

Góc phải hiển thị độ no, vệ sinh, năng lượng, tâm trạng và thân thiết. Vuốt, chạm chân, cho ăn, dọn cát, lau lông và chơi bóng đều giúp tăng thân thiết. Mỗi 20 điểm mở một cấp, từ Làm quen đến Người nhà ở cấp 5.

## Đi dạo và mua sắm

Đến gần cửa và nhấn **Q** để ra phố. Buổi sáng, phím E ở cửa vẫn đưa An đến văn phòng. Sau giờ làm, E và Q ở cửa đều mở chuyến đi dạo.

Ngân sách mỗi ngày là 100.000 đ, đặt lại sau khi ngủ. Đến quầy dưới mái hiên sọc, nhìn gói hạt cá hồi 65.000 đ hoặc cam 32.000 đ rồi nhấn E. Một gói có ba khẩu phần. Mỗi lần cho ăn tự dùng một phần nếu còn. Túi chứa tối đa 12 phần.

Khi đứng sát quầy, nhấn **1** mua bóng chuông 24.000 đ để Mực vui hơn khi chơi hoặc **2** mua đệm 52.000 đ để Mực có thêm chỗ nghỉ. Hai món này dùng được qua nhiều ngày. Nhấn **Tab** để xem đồ và tiền còn lại.

Qua phía công viên để cho cá koi ăn hoặc ngồi nghỉ trên ghế gỗ. Nếu đã mua cam, An sẽ ăn cam trên ghế. Nhìn vào cửa sảnh **An Bình** đối diện tiệm rồi nhấn E. Thang máy nối sảnh tầng 1 với căn hộ tầng 5.

| Phím | Tác dụng |
|---|---|
| WASD, chuột | Di chuyển và nhìn quanh |
| E hoặc chuột trái | Tương tác |
| F | Đánh thức hoặc gọi Mực trong phòng |
| Q | Chạm chân Mực đang ngồi hoặc ra phố khi nhìn cửa |
| B hoặc T | Lau lông hoặc chơi bóng |
| 1 hoặc 2 | Mua bóng chuông hoặc đệm tại quầy |
| Giữ C | Cúi xuống |
| F1 | Bật hoặc tắt hướng dẫn |
| F2 | DLSS Quality trên GPU hỗ trợ hoặc TAA gốc |
| F3 | Chuyển giữa Chi tiết cao và Cân bằng |
| F4 | Bật hoặc tắt nhịp bước camera |
| Giữ chuột phải | Nhìn gần, 64° → 38° |
| G | Thả chuột vải để Mực săn |
| P | Chụp khoảnh khắc vào album |
| Space | Canh nhịp chăm sóc khi thanh xuất hiện |
| J | Đổi giữa túi đồ và nhật ký |
| H | Ẩn hoặc hiện giao diện |
| Tab | Chọn ý định, xem túi đồ và nhật ký |
| V | Để Mực tự quyết |
| R, rồi R lần nữa | Ngủ đến sáng hôm sau |
| Esc | Chỉnh âm lượng nhạc và hiệu ứng, đổi nhân vật, quản lý phòng hoặc thoát |

Game giới hạn ở 60 FPS. Khi mới cài, game dùng Chi tiết cao. Nếu trong phòng bị chậm, nhấn **F3** để dùng Cân bằng. Chế độ này giảm bóng ở xa, tắt phản xạ và chiếu sáng gián tiếp trong không gian màn hình. Lựa chọn được lưu trên máy.

## Lưu tiến độ

Game tự lưu mỗi phút, sau hành động, khi tạm ngừng ứng dụng và khi thoát. Nếu đang thực hiện một hành động, game lưu sau khi xong. Khi quay lại, Mực đói hơn và giảm vệ sinh, tâm trạng theo thời gian vắng mặt, đồng thời hồi năng lượng. Thời gian tính tối đa 8 giờ. Độ thân thiết và ngày trong game được giữ nguyên.

Tệp **muc-v3.json** nằm trong thư mục **%USERPROFILE%\AppData\LocalLow\Moc Studio\Muc**, cạnh bản dự phòng **muc-v3.json.bak**. Game tự thử bản dự phòng nếu tệp chính lỗi. Nếu cả hai đều hỏng hoặc bản lưu mới hơn phiên bản game, game tạm ngừng ghi để bảo vệ dữ liệu.

## Nguồn

- Mực được chỉnh từ các bản gốc `Art/Cat/Walk.fbx`, `Art/Cat/Blink.fbx` và `Art/Nap/Nap.fbx` theo bốn ảnh `1.jpeg` đến `4.jpeg`. Bản Blender dùng Hair Curves. Unity dùng lông dạng dải theo hai mức chi tiết và chuyển động riêng của game. Tạo lại FBX trong `Art/Studio/Game` bằng `blender -b -P Art/Studio/game_cat.py -P Art/Cat/lod.py -- --stage`.
- Trong Blender 5.3, mở `Art/Studio/Muc.blend`, chọn `Muc_Rig` và mở NLA Editor. Chỉ bật một track tại một thời điểm. Ở 30 FPS, Idle dùng khung 1–120, Walk 1–36, Sit 1–90, Stretch 1–100, Pounce 1–75. Tắt các track để tự chỉnh chín thuộc tính `Expr_*` trên rig. Hai người trong bản studio dùng MPFB 2.0.18, độc lập với model chuyển động trong Unity.

- `Art` chứa model Blender 5.3 và script tạo hình. `Art/report.py` tạo chân dung trong nhật ký và màn hình thử game từ ảnh có sẵn. `Art/screens.py` tạo hình nền và hai lịch. 18 âm thanh trong `Assets/Sound` do ElevenLabs Sound Effects v2 tạo, chạy ngoại tuyến.
- [Chân dung hư cấu](Art/An/An.png) của An do gpt-image-2.5-sunburst tạo qua I2 Gateway theo [mô tả](Art/An/prompt.txt). Ngoại hình do nhóm thiết kế lựa chọn.
- Khu phố gồm các model trong `Art/Street`, `Art/Shop` và `Art/Park`. Ánh sáng bầu trời và hậu cảnh ngoài cửa sổ dùng [Sunset JHB Central](https://polyhaven.com/a/sunset_jhbcentral) của Poly Haven, giấy phép CC0. Các bề mặt mới dùng [pavement 02](https://polyhaven.com/a/pavement_02), [painted plaster wall](https://polyhaven.com/a/painted_plaster_wall) và [weathered brown planks](https://polyhaven.com/a/weathered_brown_planks).
- Bề mặt [white oak veneer](https://polyhaven.com/a/white_oak_veneer), [oak veneer 01](https://polyhaven.com/a/oak_veneer_01), [rough linen](https://polyhaven.com/a/rough_linen) và [white plaster 02](https://polyhaven.com/a/white_plaster_02) từ Poly Haven theo [CC0](https://polyhaven.com/license).
- `Assets/HomeRules.asset` chứa giá, ngân sách và thời gian đánh thức. `Assets/Resources/Evening.wav` là nhạc piano tạo từ `Art/Foley/evening.py`. Khăn, bóng, đệm và hạt hiệu ứng dùng hình học Unity tạo lúc chạy.
- `HomeCheck.Run` kiểm cảnh và dữ liệu. `Apartment.Player` tạo bản Windows từ cảnh đang lưu. `Apartment.Build` dựng lại cảnh, ghi đè chỉnh sửa thủ công trong Home.unity rồi tạo bản Windows.
- Đo hai chế độ đồ họa bằng `& ./Art/QA/Frames.ps1`. Chụp menu, chỉ số, túi đồ và quầy hàng bằng `uv run --with pillow python Art/QA/Hud.py` trên Windows.
- Kiểm tra bản Windows từ thư mục gốc bằng PowerShell với `& ./Art/QA/Play.ps1 -Round 15 -Case full`. Lượt chạy ẩn ghi đè ảnh và log kiểm tra tại `Art/QA/R15/full`, bỏ qua dữ liệu lưu cá nhân.
- Kiểm tra hai tiến trình bằng `& ./Art/QA/Coop.ps1`. Bài thử chỉ nghe trên 127.0.0.1, cổng 28741. Ảnh và log ở `Art/QA/Coop`. Model nhân vật và ảnh lựa chọn dựng bằng `Art/People/people.py` trong Blender, nhật ký Linh dùng `Art/People/journal.py`.
