# Mực · Giai đoạn 2 · Vòng 11–20

Unity 6000.3.29f1, HDRP 17.3, D3D11. Một cảnh Home. Giữ nguyên tài nguyên gốc. [Bản sao trước sửa](Before/)


## Loop 11 · Ánh sáng và nhịp ngày đêm

**Review** — Home.Refresh chuyển sáng/tối theo cờ bữa tối hoặc làm việc. HDRP có nắng và bóng mềm, không có probe phòng. CatNeeds không đọc giờ.

**Report** — Dùng thời gian trong game, nội suy màu, hướng, cường độ nắng và ánh sáng hắt. Thêm probe giới hạn trong phòng. Tăng hoạt động buổi sáng, ưu tiên ngủ muộn, ưu tiên đói trước ngủ.


**Fix & Upgrade** — Đã chuyển ánh sáng phòng và phố theo phút, giảm nắng từ 18:00 đến 19:30, chỉnh màu đèn hắt và thêm probe 128 px cập nhật theo yêu cầu. Sửa lỗi thuộc tính HDRP chỉ đọc trong lần biên dịch đầu. Mực thích chơi buổi sáng, dễ ngủ từ 20:30, vẫn ưu tiên đói. Đã kiểm 07:00, 18:35, 20:29, 20:30 và độ sáng giữa chuyển tiếp trong Editor.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 11](Loop11.log)

## Loop 12 · Vật liệu, shader và hậu kỳ

**Review** — 432 vật liệu HDRP, nhiều vật thể dùng độ bóng 0,33. Cao su PC có metallic 0,48. Bảy bộ texture có normal và mask nhập đúng kiểu.

**Report** — Sao lưu thư mục Finish. Phân biệt vật liệu vải, đá, gỗ, da, kim loại, nhựa, lông, bể cá và đồ ăn. Kiểm normal, mask tuyến tính, giữ các shader tự phát sáng và alpha. Cân màu hậu kỳ theo giờ, so ảnh trước và sau.


**Fix & Upgrade** — [426 vật liệu Lit đã cân chỉnh](Materials.log), giữ 6 Unlit. Thêm cân bằng trắng, độ tương phản và bloom theo giờ. Probe tự động không cấp ảnh trong trình chạy ẩn. Đã sửa bằng cách chụp cubemap HDRP theo thay đổi ánh sáng. [Build Windows](Build12.log) đạt. [Kiểm điểm ảnh](Frames12.log) đạt ở 128 px, độ sáng từ 0,002 đến 13,89 và số lần cập nhật từ 1 lên 2. [07:00](Light420.png) · [18:00](RoomOriginal.png) · [18:45](Light1125.png) · [21:00](Light1260.png).

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 12](Loop12.log)

## Loop 13 · Camera góc nhìn thứ nhất

**Review** — Cúi theo Lerp tuyến tính mỗi khung, nhấp nhô còn độ lệch khi dừng. Nhiều thao tác luôn lấy 64° làm góc xuất phát.

**Report** — Giữ chuột phải phóng gần ở 38°, điều chỉnh tốc độ chuột theo góc, F4 giảm rung. Làm mượt theo thời gian, giữ góc nhìn lúc bắt đầu tương tác. Kiểm tại 30 và 144 FPS.


**Fix & Upgrade** — Giữ chuột phải để quan sát, góc nhìn từ 64° xuống 38°. Nội suy mũ cho cúi và zoom. F4 tắt nhịp bước. Các hoạt ảnh chăm sóc, sinh hoạt và đi phố trả đúng góc ban đầu. Kiểm góc sau 0,5 giây ở 30 và 144 FPS, sai số dưới 0,001°.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 13](Loop13.log)

## Loop 14 · Giao diện và túi đồ

**Review** — Một dòng trên trang nhật ký chứa cả bốn món và ngân sách. Thiếu tổng quan việc tối đã làm, quầy không phân biệt đồ đủ tiền.

**Report** — Tab mở túi có ảnh Mực và tiến độ, J chuyển sang nhật ký cũ. Giữ điều hướng chuột và phím, phản hồi đồ đã mua hoặc thiếu tiền, kiểm chụp màn hình mở rộng.


**Fix & Upgrade** — Thay dòng kho bằng trang Tab có ảnh Mực chụp trong game, tiến độ bốn việc, số khẩu phần và thông tin từng món. J xem nhật ký, hỗ trợ nút chuột. Quầy báo số tiền thiếu. Editor kiểm ảnh và tham chiếu. Đã mở rộng bài chụp HUD, sẽ chạy trong tổng kiểm.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 14](Loop14.log)

## Loop 15 · Hướng dẫn theo tình huống

**Review** — F1 luôn hiện khối chữ cố định. Nhãn trái, phải ngoài phố có thể sai khi xoay camera. Cờ hướng dẫn không lưu lần bật lại.

**Report** — Dùng chung mục tiêu giữa HUD và bảng chăm sóc. Chỉ hướng quay, khoảng cách, điểm tương tác, bước tiếp theo. Ưu tiên đói. Lưu trạng thái F1.


**Fix & Upgrade** — Hướng dẫn F1 theo mục tiêu, khoảng cách ngang, hướng camera và vật đang nhìn. Tự chọn đường về khi Mực đói và đang ở phố. Kiểm bốn hướng và lưu thiết lập hiển thị.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 15](Loop15.log)

## Loop 16 · Chăm sóc chủ động

**Review** — Tương tác tự chạy. Chưa có phân biệt giữa chủ động chăm sóc và để hoạt ảnh chạy hết.

**Report** — Thêm canh nhịp theo điểm chạm của năm thao tác, chỉ nhận lần bấm đầu. Nhấn Space hoặc chuột trái đúng vùng được thêm thân thiết và tâm trạng. Máy chủ xác nhận, giữ nguyên kết quả cơ bản khi bỏ lỡ.


**Fix & Upgrade** — Thêm nhịp Space hoặc chuột trái cho năm thao tác, thêm tối đa 1 điểm thân thiết và 3 điểm tâm trạng. Chủ phòng tự đối chiếu pha hoạt ảnh. Kiểm mốc đúng, sớm và muộn cho từng hành động. Bài thử bấm trùng trong HUD và hai người đã sẵn sàng cho bản Windows.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 16](Loop16.log)

## Loop 17 · Săn mồi

**Review** — Bóng T chạy theo hoạt ảnh dựng sẵn. Hệ thống tìm đường hiện có đủ điểm trong phòng nhưng không nhận đích người chơi chọn.

**Report** — Thêm G ngắm sàn để thả chuột vải. Dùng lại đường đi của Mực, từ chối điểm bị chắn hoặc sát người, dừng bằng F. Chủ phòng xác thực đích, đồng bộ vị trí mồi, ba lần bắt tăng thân thiết. Thử chơi thật bằng kiểm tra ẩn.


**Fix & Upgrade** — Chuột vải 17,3 cm dùng lại, kiểm góc ngắm, khoảng cách, vùng nội thất và đường đi. F dừng săn. Sau ba lần bắt cộng 3 thân thiết. Chủ phòng điều khiển Mực và gửi đích. Kiểm biên ngắm sàn trong Editor, thêm thử ba lần bắt liên tiếp trên Windows.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 17](Loop17.log)

## Loop 18 · Sinh hoạt và nhiệm vụ

**Review** — Danh sách công việc tối lặp cố định. Bộ đếm săn mồi chỉ ở trong bộ nhớ.

**Report** — Luân phiên ba cặp nhiệm vụ phụ, trao hai điểm thân thiết và một dấu hoàn thành mỗi ngày. Lưu cả dấu, số lần bắt và tiến độ bằng JSON hiện có. Đồng bộ qua túi đồ. Giữ điều kiện ngủ cũ.


**Fix & Upgrade** — Thêm ba bộ việc phụ luân phiên theo ngày, dấu hoàn thành và thưởng +2 thân thiết. Lưu errand/stamps/catches vào JSON v3 hiện có, đồng bộ cùng chủ phòng. Chơi săn mồi hoàn thành bộ phụ thứ ba. Giấc ngủ vẫn không bị khóa. Kiểm bộ lặp ngày 1–3, chống lặp và reset khi ngủ.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 18](Loop18.log)

## Loop 19 · Hiệu năng và biên

**Review** — Cảnh có 332 renderer. LateUpdate luôn cập nhật lông, tay, hiệu ứng và nhạc. Probe đã giới hạn theo mốc nhưng mỗi ảnh vẫn có thể gọi nặng. Không có báo cáo memory trong bản gốc.

**Report** — Thêm bộ đo CPU, heap, draw call và probe update. Giãn đo lông xa, bỏ hiệu ứng khi ẩn, giới hạn probe ngoài hành động. Kiểm spam phím, điểm săn nằm trong nội thất, túi đầy và hành động lúc Mực đói.


**Fix & Upgrade** — Giãn hoạt ảnh ngồi khi mèo xa, tắt hiệu ứng khi HUD ẩn, thêm PerfAudit độc lập và kiểm heap, FPS, p95, renderer, probe. Kiểm HomeCheck không bắt buộc component runtime. Sửa lỗi kiểm tra component không có trong scene trước Start. Chuẩn bị đo bản Windows.

**Verify** — Unity biên dịch thành công, mở Home và kiểm tra thành phần, liên kết, tài nguyên. [Log vòng 19](Loop19.log)

## Loop 20 · Tổng kiểm giai đoạn 2

**Review** — Đã thêm 10 hệ thống mới, cần kiểm lại build cuối, ảnh HUD, probe, 22 thao tác cũ và dữ liệu nhiệm vụ mới.

**Report** — Chạy HomeCheck, Frames, PerfAudit, HUD desktop ẩn, co-op, Play R15 full. Kiểm log lỗi, ảnh mới, CRC ZIP và README. Ghi giới hạn FPS, GPU, network và kỹ thuật thủ công.


**Fix & Upgrade** — Chốt bản Windows sau toàn bộ thay đổi. Frames đo Room và Street ở Original/Balanced, 6 lượt, DLSSDetected=True, 59,95–60,01 FPS, render 1068×602. Probe HDRP custom 128 px hoạt động. HUD chạy trên desktop ẩn đủ Menu, Care, Zoom, Bag, Journal, Timing, Hunt, Shop. Co-op localhost hoàn tất cho An và Linh, gồm kết nối, chăm sóc chung, ăn uống, mua sắm, về nhà và ngắt kết nối an toàn. Play R15 full hoàn tất 22 mốc, nhiệm vụ, ngày đêm, mua sắm và săn mồi. PerfAudit ghi median 59,97 FPS, p95 47,19 ms, heap 480056097 byte, delta 39456 byte, 142 renderer, probe 128 px.

**Verify** — Build Windows thành công. Muc.exe, Assembly-CSharp.dll, level0, UnityPlayer.dll và nvngx_dlss.dll tồn tại. Quét Build20.log, Frames20.log, Full20.log, An20.log, Linh20.log, Hud20.log, Perf20.txt không thấy exception, shader error, assertion, rendering stop hoặc lỗi biên dịch. ZIP 191 entry đọc toàn vẹn, có CRC hợp lệ. [Frames20](Frames20.log) · [Full20](Full20.log) · [An20](An20.log) · [Linh20](Linh20.log) · [Hud20](Hud20.log) · [Perf20](Perf20.txt) · [Build20](Build20.log)
