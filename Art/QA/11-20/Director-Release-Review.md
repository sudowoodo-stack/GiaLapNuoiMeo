# Mực · Game Director Release Review

Ngày đánh giá 2026-12-28. Bản kiểm tra dùng `Build/Muc.exe`, QA Loop 20 và một phiên chơi trực tiếp.

## Kết luận

Đây là vertical slice có chất lượng hình ảnh tốt, core loop đã chơi được. Chưa nên bán ngay. Cần một release candidate sau khi đóng bốn blocker P0.

## Điểm đã đạt

- Phòng trọ 30 m² có nhận diện rõ, ánh sáng ngày đêm đẹp, vật liệu đủ chiều sâu.
- Mực có silhouette và lông nổi bật. Gọi Mực cho phản hồi thấy ngay.
- Chăm sóc, túi đồ, nhiệm vụ, mua sắm, phố, săn mồi và co-op đã nối thành một vòng chơi.
- QA Loop 20 đạt 22 mốc gameplay, HUD desktop ẩn, co-op An/Linh và build Windows.
- Frames đo 59,95–60,01 FPS ở Room và Street với DLSSDetected=True.

## Quan sát phiên chơi trực tiếp

- Màn hình chọn nhân vật rõ. Solo, co-op và âm lượng dễ tìm.
- HUD đầu game hiển thị quá nhiều phím cùng lúc. Người mới phải nhớ F, C, G, Tab, F1, H và Esc.
- F1 giải thích tốt nhưng vẫn là tính năng người chơi phải tự biết để gọi. Chưa có chuỗi hướng dẫn bắt buộc trong 60 giây đầu.
- Sau khi gọi, Mực đi tới người chơi. Sau khi cúi, Mực có thể rời khỏi khung hình. Hành động ăn có phản hồi hình ảnh nhưng thông báo kết quả chưa đủ rõ.
- Túi đồ dễ đọc. Phần thưởng cấp thân thiết và lý do làm nhiệm vụ chưa đủ nổi bật.
- QA scripted chứng minh hệ thống chạy. Chưa chứng minh người mới tự tìm mục tiêu mà không bật F1.

## Blocker P0 trước khi bán

1. Gói ZIP còn `Muc_BurstDebugInformation_DoNotShip`. Tạo gói release sạch.
2. ZIP chưa có README, EULA, thông tin hỗ trợ và danh sách giấy phép third-party.
3. Xác minh quyền thương mại cho FBX, texture, âm thanh và các file tạo qua ElevenLabs.
4. Co-op mới kiểm localhost. Chưa được quảng bá là online multiplayer trước khi kiểm hai máy và xử lý NAT, mất kết nối, version mismatch.

## Ưu tiên nâng cấp

### P0 · First session

- Thêm onboarding ba bước trong phòng
- Gọi Mực, vuốt Mực, cho ăn
- Hiện phím và mục tiêu gần tâm màn hình
- Cho phép bỏ qua và đánh dấu việc phụ là tùy chọn
- Auto-focus bát khi mục tiêu là cho ăn
- Giữ HUD và camera ổn định trong lúc care action

### P1 · Khả năng bán lâu dài

- Thêm gamepad, rebind, scale UI và phụ đề toàn bộ
- Thêm waypoint rõ cho phố, cửa hàng và công viên
- Thêm album ảnh, 5 trang kỷ niệm và phần thưởng cosmetic theo bond
- Tạo thêm 7 ngày nội dung với biến thể routine, đồ chơi và điểm đến
- Cân bằng economy. Bóng và đệm không nên mua hết trong ngày đầu rồi hết mục tiêu chi tiền
- Chạy test hai máy thật, reconnect, host migration hoặc thông báo giới hạn rõ ràng

### P2 · Polish

- Feedback timing bằng icon, âm thanh và thanh nhịp rõ hơn
- Giảm foot sliding và cải thiện chuyển cảnh camera
- Balanced tự bật khi frame-time vượt ngưỡng
- Thêm crash log, opt-in telemetry, Steam Cloud và achievements

## Mô hình kiếm tiền đề xuất

- Bản premium một lần. Giá thử nghiệm 149.000–179.000 đồng hoặc 9,99 USD.
- Demo miễn phí giới hạn một ngày trong game.
- Launch discount 15% trong hai tuần.
- Không quảng cáo, loot box, energy timer hoặc bán chỉ số chăm mèo.
- DLC trang trí sau khi có dữ liệu D7. Giá thử nghiệm 49.000 đồng mỗi gói.
- DLC chỉ mở skin Mực, vòng cổ, đồ phòng, emote, preset ánh sáng và OST.
- Chủ phòng mua DLC thì khách co-op nhìn thấy nội dung trong phòng.
- Giá trên là giả thuyết sản phẩm, chưa phải kết quả kiểm chứng thị trường.

## Cổng phát hành

Chỉ mở bán khi đạt đủ các điều kiện sau

- Gói sạch, có README, EULA và third-party notices.
- Quyền thương mại asset được lưu trong hồ sơ phát hành.
- 5 người chơi mới hoàn thành tutorial trong 10 phút mà không cần F1.
- 10 phiên fresh-save đo D1, D7, thời lượng phiên, hoàn tất routine và tỷ lệ mời co-op.
- Hai máy Windows chạy co-op ít nhất 30 phút, có kiểm mất kết nối.
- Máy tối thiểu đạt frame-time ổn định. Không dùng median 60 FPS làm cam kết duy nhất.
- Store page có trailer, ảnh gameplay thật, cấu hình, ngôn ngữ, chính sách hoàn tiền và hỗ trợ.

## Quyết định

Giữ bản hiện tại làm demo nội bộ và vertical slice. Hoàn thành P0 trước, sau đó phát hành demo một ngày. Chỉ mở bán bản premium khi playtest người mới và kiểm quyền asset đạt.
