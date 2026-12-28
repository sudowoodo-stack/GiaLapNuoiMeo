# Mực · 10 vòng nâng cấp Unity

## Loop 1 · Lõi và cấu trúc

**Review** — Unity 6000.3.29f1, HDRP. Một cảnh Home, 18 script, 27 FBX, 10 asset cấu hình, 18 MP3, không có tệp .prefab riêng. Bản Windows R15 chạy được bài cat, chưa thấy lỗi C# hoặc null.

**Report** — Có nguy cơ khách dùng nhầm trạng thái chủ sau lỗi bắt tay, khách bỏ lỡ lệnh khi đang diễn hoạt, model thiếu xương hoặc lệch slot LOD gây lỗi. Sửa đường khôi phục, giữ lệnh kế tiếp và thêm kiểm tra cảnh, rig, âm thanh, LOD khi build.


```mermaid
flowchart TD
  FBX[27 FBX và vật liệu] --> Apartment[Editor / Apartment.Create]
  Apartment --> Scene[Home.unity]
  Scene --> H[Home trên Camera]
  H --> I[Input và IMGUI / RoomMenu / Character]
  H --> Cat[CatLife / Coat / Swimming]
  H --> Room[RoomActions / Lift / Outing]
  H --> Hands[Fingers / FoodMotion / WaterMotion]
  H --> Pair[Together / Companion]
  Pair --> PairLink[TCP / PairLink]
  H --> Prefs[PlayerPrefs]
  QA[CheckHome / PairTest / FrameBudget] --> H
```

**Fix & Upgrade** — Đã bảo vệ lần đồng bộ đầu, chờ lệnh tiếp theo khi khách còn bận, kiểm tra khớp và thứ tự LOD trong quy trình build. HomeCheck kiểm tra 385 đối tượng và 117 tham chiếu.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 1](Loop1.log)

## Loop 2 · Kiến trúc

**Review** — Home.cs dài 799 dòng, chứa logic chạy thử. Cảnh dùng một Home ghép từ nhiều phần, chưa có asset dữ liệu gameplay.

**Report** — Giá và thời gian viết cứng ở nhiều nơi. Tách kịch bản thử, tạo HomeRules trong Inspector cho ngân sách, giá và thời gian thức, thêm sự kiện kết thúc hành động để tách hệ thống phản hồi.


**Fix & Upgrade** — HomeRules.asset đã gắn vào Home, tách HomeTest và thêm ActionCompleted. Sửa lỗi lúc chèn dòng cấu hình, kiểm tra lại 118 tham chiếu.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 2](Loop2.log)

## Loop 3 · Chỉ số và AI

**Review** — CatLife đi theo lượt, có đường tránh vật cản và nhảy khỏi giường, chưa có mô hình nhu cầu.

**Report** — Thêm năm chỉ số giới hạn, máy trạng thái có ưu tiên ngủ, đòi ăn, chạy chơi và đi tự do. Chủ phòng cập nhật và gửi trạng thái cho khách, kiểm tra giới hạn và ưu tiên.


**Fix & Upgrade** — Thêm CatNeeds, tám trạng thái hành vi và đồng bộ. Đã thử ngưỡng đói khi có/không có thức ăn, ngủ, chơi và giới hạn 0–100.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 3](Loop3.log)

## Loop 4 · Tương tác

**Review** — Home, Together, Fingers, hình học trong Home.unity và 27 FBX có vuốt, chạm chân, cho ăn, nước, cát. Thiếu bóng và khăn.

**Report** — Thêm tắm khô bằng khăn B và chơi bóng T, dùng vật thể thủ tục thay model còn thiếu, hoạt ảnh tay, phản ứng Mực, phản hồi chỉ số. Mở rộng cả máy chủ, khách và kịch bản QA.


**Fix & Upgrade** — Đã gắn B và T vào tay, khăn, bóng và logic chủ phòng. Kiểm tra mức vệ sinh, tâm trạng và năng lượng. Đã thêm kịch bản chơi đơn và hai tiến trình để chạy ở vòng tổng kiểm.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 4](Loop4.log)

## Loop 5 · Tiến trình và cửa hàng

**Review** — Quầy ngoài phố chỉ có hạt và cam. Ngân sách suy ra từ hai cờ, túi hạt chỉ để trưng bày.

**Report** — Thêm sổ chi trong ngày, túi chứa ba khẩu phần cá hồi, bóng tốt hơn, đệm nghỉ, năm cấp thân thiết. Phím 1/2 tại quầy, Tab xem đồ, đồng bộ qua chủ phòng, giữ bữa cơ bản.


**Fix & Upgrade** — Mua hạt được ba phần, dùng một phần mỗi lần cho ăn. Bóng chuông tăng tâm trạng, đệm là chỗ nghỉ. Đã kiểm giao dịch vượt ngân sách, mua trùng, giữ đồ qua ngày và cấp 5.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 5](Loop5.log)

## Loop 6 · Dữ liệu và thời gian vắng mặt

**Review** — Refresh ghi PlayerPrefs trước khi sự kiện thưởng chạy, thiếu đèn, rèm, nhu cầu và đồ.

**Report** — Nhập dữ liệu v1/v2, ghi JSON v3 nguyên tử với bản dự phòng, kiểm tra phiên bản, không ghi dữ liệu chủ lên máy khách. Lưu sau hành động, mỗi phút, khi tạm dừng hoặc thoát. Vắng mặt tối đa 8 giờ, không giảm thân thiết.


**Fix & Upgrade** — Ghi tạm và thay tệp, giữ bản dự phòng, tách dữ liệu khách. Thử nạp lại, bản mới v4, tệp hỏng, mốc âm, 1,5 và 24 giờ bằng thư mục tạm.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 6](Loop6.log)

## Loop 7 · Giao diện

**Review** — Home.OnGUI, RoomMenu và nhật ký IMGUI chưa cho biết nhu cầu. Dòng phố ghi tầng 5, chiều rộng cố định làm tràn chữ.

**Report** — Tách HUD, thêm chỉ số có số và tên, hướng dẫn lần đầu và F1, bố cục theo màn hình, popup theo độ dài, hiển thị tiền và sửa chỉ dẫn.


**Fix & Upgrade** — Chuyển OnGUI sang Hud.cs, thêm thanh số và màu, hướng dẫn F1, Tab, phím mua đồ và thông báo co theo chữ. Kiểm qua trình biên dịch và kiểm tra cảnh, chưa đo trực quan HUD ở mọi độ phân giải.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 7](Loop7.log)

## Loop 8 · Cảm giác tương tác

**Review** — Có 18 SFX, chưa có nhạc nền hay hạt. Tay đổi hướng đột ngột khi bóng chạm chân, âm lượng cố định.

**Report** — Nhạc piano gốc lặp, âm lượng nhạc và hiệu ứng riêng. Tim, bọt và sao theo tiếp xúc. Làm mượt nhịp tay, làm rõ phản ứng khi chơi và tắm.


**Fix & Upgrade** — Nhạc Evening dài 48 giây stereo, đo −18,7 LUFS và −5 dBTP, tự giảm khi tương tác. Hai thanh âm lượng, ba loại hiệu ứng tái sử dụng, chuyển động tay mượt. Đã kiểm tải audio trong Unity, chưa nghe trên loa thực.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 8](Loop8.log)

## Loop 9 · Hiệu năng và biên

**Review** — Mốc phòng 48,58–58,16 FPS. Update cập nhật mèo ngồi ngay cả khi ẩn, đọc tên quạt liên tục. Người chơi đơn gọi liên tiếp, bát khóa buổi sáng ngay cả lúc rất đói, cửa hàng thiếu phản hồi khi hết tiền.

**Report** — Bỏ cập nhật khi ẩn, nhớ trục quạt, giảm chi phí bóng đèn, chặn gọi dồn, cho ăn khẩn cấp không tính tiền và giải thích khi không mua được.


**Fix & Upgrade** — Đã lưu trục quạt, bỏ hoạt ảnh ngồi khi mô hình khuất, giảm việc ghi lại blend shape, chỉnh độ phân giải bóng ba đèn, giới hạn gọi mèo mỗi giây và bổ sung phản hồi thiếu tiền cùng bữa sáng khẩn cấp. [Build](Build9.log) và [hai tiến trình An và Linh](Coop9.txt) đạt, gồm tắm, bóng, tranh chấp và mất kết nối. [Đo 3 lần mỗi cảnh](Frames9.log) trên RTX 3060, D3D11, 1600 × 900, DLSS 1068 × 602. Phòng 36,01–38,56 FPS, tắt SSR và SSGI 40,85–41,20 FPS. Phố 59,12–60 FPS. Có ứng dụng khác sử dụng GPU, chưa đạt 60 FPS ổn định trong phòng.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 9](Loop9.log)

## Loop 10 · Tổng kiểm và đóng gói

**Review** — Đã rà 28 script, cảnh Home duy nhất, HomeRules, 432 vật liệu, 27 FBX, HUD, menu, dữ liệu v3, điều kiện kết nối và bài thử. Không có prefab độc lập. WalkPose đọc biểu cảm từ mesh đã ngừng cập nhật. Sin ở cuối bước nhảy có thể âm rất nhỏ trong khi kết nối đòi gait ≥ 0. Nhật ký báo ngủ ở phố, Tab có thể bị khóa lúc đồng đội tương tác. Kiểm giá đang cố định theo mặc định.

**Report** — Tách chuyển động mắt và tai khỏi tư thế ngồi, giới hạn gait và kiểm nhảy qua hai tiến trình. Chỉnh chỉ dẫn, khóa thao tác trùng, bảo vệ trạng thái và bản lưu, tách bài kiểm giá khỏi cấu hình thật, kiểm mesh và vật liệu. Cho chọn chế độ nhẹ, đo lại ở hai cảnh. Bổ sung kiểm mua bóng và đệm, ảnh và log mới, hướng dẫn, bản Windows và kiểm tra ZIP.



**Fix & Upgrade** — Tách chớp mắt và giật tai cho từng tư thế. Sửa đồng bộ lúc nhảy, xóa trạng thái ngủ khi chơi, chặn vào phòng khi không thể lưu và bỏ lệnh trùng. Sửa nhật ký ở phố và cho phép đóng nhật ký khi bạn chơi đang bận. Đã gộp phím chăm Mực xuống một dòng sau khi xem ảnh HUD. Bổ sung F3, tách dữ liệu kiểm giá, kiểm toàn bộ renderer, mở rộng bài thử Windows và cập nhật hướng dẫn. Bài chụp HUD đầu tiên trả ảnh đen, đã chuyển sang desktop ẩn riêng và thêm điều kiện kiểm ảnh. Đã xuất lại bản Windows trong vòng này và chạy lại toàn bộ bốn bài thử trên cùng bản đóng gói.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 10](Loop10.log)

## Kết quả trên bản Windows

| Phạm vi | Bằng chứng | Kết quả |
|---|---|---|
| Biên dịch và cảnh | [Unity](Loop10.log) · [Windows x64](Build10.log) | Kiểm 385 đối tượng kể cả đối tượng ẩn, 118 tham chiếu của Home, 332 renderer cùng mesh và vật liệu. Có 561 tệp tài nguyên, 569 GUID metadata duy nhất tính cả thư mục. Không phát hiện lỗi biên dịch C# hay thiếu liên kết trong phạm vi kiểm. |
| Nhu cầu và dữ liệu | [Kiểm tra Editor](../../../Assets/Editor/HomeCheck.cs) · [Tệp lưu tạm](../../../Assets/Editor/SaveCheck.cs) | Kiểm thứ tự ưu tiên của mèo, giới hạn chỉ số, giao dịch, JSON, bản dự phòng, từ chối bản lưu mới hơn, thời gian âm và giới hạn tám giờ. |
| Chơi đơn | [Log hai ngày](Full10.log) · [Ảnh sinh hoạt](Sinh-hoat.jpg) | 22 thao tác chính, qua hai ngày đến 07:00 ngày 3. Đã thử lau lông, ném bóng, dọn đạo cụ, đi làm và làm tại nhà, ăn, uống, né bát, đi thang máy. Đã tạo mới và kiểm thời điểm của 52 ảnh. Mực tự đi 2,12 m trong 24 giây mô phỏng ở đoạn cuối. |
| Kinh tế | [Kịch bản thử](../../../Assets/HomeTest.cs) | Ngày 1 mua hạt và cam còn 3.000 đ. Sau hai lần cho ăn còn một phần hạt. Ngày 3 mua bóng chuông và đệm còn 24.000 đ, từ chối mua trùng và kiểm đệm có trong phòng. |
| Giao diện | [Ảnh chụp](Giao-dien.jpg) · [Log](Hud10.log) | Tách bài chụp giao diện khỏi ảnh camera, kiểm độ phân giải, thời điểm và độ biến thiên màu. Đã xem menu, hướng dẫn chăm sóc, nhật ký và quầy hàng ở 1600 × 900. |
| Hai người | [Chủ An](An10.log) · [Khách Linh](Linh10.log) | Kết nối TCP qua 127.0.0.1, thấy mèo thức, nhảy, tiếp đất, gọi về, lau lông và chơi bóng. Hai phía đồng bộ độ thân thiết, từ chối lệnh nước khi đang cho ăn, đi phố mua cam, quay về, khách ngắt giữa thao tác. |
| Đồ họa | [12 mẫu đo](Frames10.log) · [Ảnh Chi tiết cao](../Frames/RoomOriginal.png) · [Ảnh Cân bằng](../Frames/RoomBalanced.png) | Giới hạn 60 FPS, không VSync. NVIDIA RTX 3060, Direct3D 11, đầu ra 1600 × 900, DLSS 1068 × 602. |

[Chơi trên Windows](../../../Build/Muc.exe) · [Tệp ZIP](../../../Builds/Muc-Hai-nguoi-Win64.zip) · [Hướng dẫn](../../../README.md)

Bản nén 169 tệp, 390.562.061 byte, kiểm CRC toàn bộ và so sánh Assembly-CSharp.dll với thư mục Build. SHA-256 của ZIP là `1F35422E949F486893FABC8131D9FFAA5E4E20222C0A301FAD661BCC1C8C0F72`.

### Hiệu năng

Ba lượt đo mỗi chế độ, mỗi lượt 80 khung hình sau 30 khung làm nóng. Cột p95 là thời gian khung hình ở phân vị thứ 95. Dưới 16,67 ms tương đương ít nhất 60 FPS.

| Cảnh và chế độ | FPS từng lượt | p95 từng lượt (ms) |
|---|---|---|
| Phòng · Chi tiết cao | 37,47 / 39,80 / 30,13 | 29,47 / 29,07 / 35,35 |
| Phòng · Cân bằng | 55,85 / 53,30 / 54,62 | 22,90 / 24,83 / 21,63 |
| Phố · Chi tiết cao | 60,00 / 59,98 / 60,00 | 16,70 / 16,92 / 16,70 |
| Phố · Cân bằng | 60,00 / 59,95 / 60,00 | 16,70 / 16,87 / 16,76 |

**F3** chuyển mức đồ họa. Mặc định giữ Chi tiết cao. Cân bằng giảm bản đồ bóng cửa sổ, tắt bóng đèn phụ gần khay cát và bóng lông ở khoảng cách xa, giữ bóng tiếp xúc dưới chân. Phản xạ và chiếu sáng gián tiếp trong không gian màn hình được tắt. **F2** điều khiển DLSS khi GPU hỗ trợ.

[Lượt đo trước khi gộp phím HUD](Frames10-before-HUD.log) ghi nhận 58,40–59,85 FPS ở chế độ Cân bằng trong phòng. Bảng trên dùng số của bản đóng gói cuối cùng. Cả hai lượt đều có ứng dụng khác đang chạy, không đủ căn cứ quy chênh lệch cho giao diện.

Chỉ đo hai góc nhìn cố định khi kết xuất ngoài màn hình. Chưa đạt 60 FPS liên tục trong phòng. Hiệu năng khi đứng sát lông Mực, mở giao diện hay chơi hai người có thể khác.

### Kiến trúc sau nâng cấp

```mermaid
flowchart LR
  Rules[HomeRules.asset] --> Home[Home trên Camera]
  Home --> Cat[CatLife và CatNeeds]
  Home --> Shop[Outing và Inventory]
  Home --> UI[Hud và RoomMenu]
  Home --> Pair[Together và PairLink]
  Home --> Action[Interact và AnimateAction]
  Action --> Event[ActionCompleted]
  Event --> Care[ApplyCare]
  Care --> Cat
  Care --> Shop
  Action --> Save[DaySave JSON và bản dự phòng]
  Home --> FX[Coat, Fingers, CareEffects và âm thanh]
  QA[HomeCheck và SaveCheck] --> Scene[Home.unity]
  Scene --> Home
```

Home vẫn dùng các tệp partial để quản lý những đối tượng dùng chung trong một cảnh. Dữ liệu cấu hình nằm trong [HomeRules](../../../Assets/HomeRules.asset). Nhu cầu, giao dịch và lưu tệp có lớp riêng. [Bản sao trước sửa](Before/) giữ mã, cảnh gốc và hướng dẫn.

### Phạm vi kiểm chứng

- Các lượt chạy ẩn dùng cờ `-checkHome` và bỏ qua dữ liệu cá nhân. Kiểm tra lưu trên thư mục tạm. Chưa thử nâng cấp trực tiếp bản lưu người chơi cũ.
- Hai tiến trình cùng máy. Chưa kiểm trên hai máy qua Internet. Giữ nguyên giao thức xác thực sẵn có, dữ liệu trao đổi không mã hóa.
- Chăm lông là tắm khô. Khăn, bóng, đệm và hạt hiệu ứng là hình học dựng khi chạy. Có thể thay bằng mẫu chi tiết tại [CareProp](../../../Assets/CatGames.cs) và [ShowItems](../../../Assets/Outing.cs). Nhạc đã kiểm tệp và thông số, chưa nghe qua loa thực.
- Log Editor có thông báo đăng nhập và không kết nối được dịch vụ đám mây Unity. Biên dịch và xuất Windows vẫn thành công. Không xóa cảnh, prefab hoặc tài nguyên gốc.
