# Mực · Full Game Audit và đề án làm lại gameplay

Ngày kiểm tra 2026-12-28. Đánh giá gồm mã nguồn, save thật, QA tự động, HUD, build Windows và một phiên chơi trực tiếp.

## Tóm tắt điều hành

Mực hiện là một vertical slice đẹp và ổn định. Phần trình bày đã vượt mức prototype. Phần chơi vẫn là danh sách việc chăm sóc tuyến tính, thiếu lựa chọn có hậu quả, thiếu khám phá và thiếu lý do quay lại ngoài việc lặp checklist.

**Quyết định** — Giữ toàn bộ nền tảng hình ảnh, căn phòng, model Mực, animation hiện có và hệ thống save. Làm lại core loop theo hướng mô phỏng quan sát hành vi, sắp đặt căn phòng và tạo kỷ niệm. Không thêm nút chăm sóc đơn lẻ.

## Bằng chứng kiểm tra

| Hạng mục | Kết quả | Ý nghĩa |
|---|---|---|
| Full QA R15 | `MUC routine True` | Vòng sáng, tối, chăm sóc, đi phố, mua sắm, ngủ chạy hết |
| HUD | 8 màn đạt ở 1600×900 | Menu, Care, Zoom, Bag, Journal, Timing, Hunt, Shop |
| Frames | Room và Street 59,99–60,00 FPS | Đạt trên RTX 3060, render 1068×602, DLSS nhận diện |
| PerfAudit | 52,23 FPS, p95 19,46 ms | Còn chênh lệch với phép đo Frames, chưa đủ cam kết 60 FPS |
| Co-op | An và Linh pass localhost | Chưa chứng minh hai máy qua Internet |
| Save | JSON v3, backup, offline decay | Nền tảng an toàn, thoát giữa action vẫn cần kiểm thêm |
| Phiên trực tiếp | Menu, gọi Mực, F1, Tab, H, Esc, ăn | Hình ảnh tốt, onboarding và phản hồi action còn yếu |

Log mới nhất — [Full](AuditFull.log) · [Frames](AuditFrames.log) · [Co-op An](AuditCoop-An.log) · [Co-op Linh](AuditCoop-Linh.log) · [HUD](AuditHud.log) · [Perf](AuditPerf.log)

## Đánh giá gameplay hiện tại

### Core loop

Vòng hiện tại là thức dậy, làm việc, hoàn thành bốn việc, đi phố, mua đồ, ngủ. Nó dễ hiểu nhưng giải đúng theo một thứ tự gần như luôn tối ưu. Người chơi không cần đọc Mực, chỉ cần hoàn thành cờ `done`.

### Nhu cầu và AI

Thanh đói, vệ sinh, năng lượng, tâm trạng và thân thiết tạo cảm giác sống. AI có đi lại tự do, tìm bát, ngủ, chơi, hỏi ăn và tránh người chơi. Tuy vậy, nhu cầu chủ yếu là bộ đếm. Cat state chưa tạo ra câu chuyện hoặc lựa chọn khó.

### Tương tác

Các action có animation và sound tốt. Timing bar tạo thêm nhịp. Hạn chế là action cho thưởng cố định, có thể spam khi đủ điều kiện, ít phản hồi dài hạn. `Tắm khô` và `Lau lông` còn chưa thống nhất tên.

### Progression

Bond lên cấp bằng các lần chăm sóc. Cấp hiện chủ yếu đổi title. Ba cặp việc phụ luân phiên, dấu hoàn thành chưa có công dụng đủ mạnh. Đồ chơi và đệm mở sớm rồi thiếu mục tiêu sử dụng tiếp.

### Co-op

Hai người cùng chia ngân sách và tiến độ. Đây là điểm khác biệt có tiềm năng. Flow hiện đòi hỏi IP và mã 32 ký tự, không có relay, chưa có reconnect hoàn chỉnh và chỉ được kiểm localhost.

### Replayability

Sau hai hoặc ba ngày, người chơi đã thấy gần hết cấu trúc. Không có personality build, ký ức mở khóa, thay đổi căn phòng có hậu quả hoặc event đủ khác nhau.

## Vấn đề cần sửa

### P0 · Trải nghiệm lần đầu

- Bảy phím xuất hiện cùng lúc ở HUD.
- F1 là hướng dẫn tốt nhưng người mới phải tự phát hiện F1.
- Mục tiêu phụ buổi sáng dễ bị hiểu là bắt buộc.
- Sau khi cúi hoặc action xong, Mực có thể ra khỏi khung hình và feedback kết quả không đủ rõ.
- QA scripted đặt sẵn camera và gọi action trực tiếp. Chưa chứng minh người mới tự tìm được mục tiêu.

### P0 · Thiết kế vòng chơi

- Bốn việc cố định đang là cổng ngủ.
- `CanFeed` và cờ bát đầy khiến cho ăn giống hoàn thành checklist hơn là đáp ứng nhu cầu thật.
- Ngủ sớm, bỏ việc phụ và ưu tiên khác nhau chưa tạo hậu quả đáng nhớ.

### P1 · Tiến trình

- Bond cấp 1 đến 5 chưa mở hành vi hoặc không gian mới.
- Chạm chân, vuốt, lau và chơi tăng bond theo công thức cố định.
- Kinh tế 100.000 đồng reset mỗi ngày, đồ chơi có thể mua hết sớm.
- Nhật ký chưa ghi lại các khoảnh khắc đặc biệt của Mực.

### P1 · Kỹ thuật phát hành

- PerfAudit và Frames cho số đo khác nhau. Cần đo frame-time khi chơi thật ở 1080p, DLSS off và GPU yếu.
- Co-op chưa kiểm hai máy, NAT, mất kết nối, version mismatch.
- ZIP còn Burst debug information. Thiếu README, EULA và third-party notices.
- Cần lưu hồ sơ quyền thương mại cho asset, SFX ElevenLabs, ảnh AI và texture.

## Đề án gameplay đặc biệt

### Định vị

**Mực là game đọc tính cách một chú mèo và biến căn phòng thành nơi hai người cùng tạo ra ký ức.**

Người chơi không chạy checklist. Người chơi quan sát tín hiệu, thử một cách chăm sóc, thay đổi căn phòng, rồi xem Mực hình thành thói quen riêng.

### Vòng chơi mới trong 15–20 phút

1. **Đọc tín hiệu** — Nhìn tai, đuôi, mắt, tiếng kêu, vị trí và thời điểm. Mỗi tín hiệu gợi ý nhiều cách hiểu.
2. **Chọn ý định** — An ủi, chơi, khám phá, ăn, nghỉ hoặc để Mực tự quyết. Mỗi ý định dùng thời gian và tài nguyên khác nhau.
3. **Sắp đặt căn phòng** — Đặt đệm, đồ chơi, đèn, rèm, bể cá, hộp giấy hoặc góc trốn. Vị trí ảnh hưởng đường đi và hành vi.
4. **Tạo một khoảnh khắc** — Chụp ảnh hoặc ghi nhật ký khi Mực tự phát hành vi mới. Khoảnh khắc trở thành phần thưởng chính.
5. **Sống với hậu quả** — Mực nhớ nơi an toàn, món ăn ưa thích, giờ chơi và người chăm. Ngày sau bắt đầu từ thói quen đã hình thành.
6. **Đi làm hoặc ra phố** — Tiền và vật phẩm mở thêm cách sắp đặt. Rời nhà khi Mực đang cần người sẽ tạo một cuộc gặp hoặc thay đổi nhỏ, không phải game over.

### Hệ thống tính cách Mực

Mỗi save có 3 xu hướng ẩn, ví dụ tò mò, nhạy cảm và hiếu động. Người chơi không nhìn thấy điểm số. Họ suy ra qua hành vi.

- Tò mò cao thích ánh sáng, bể cá và đồ vật mới.
- Nhạy cảm cao thích góc trốn, tiếng nhỏ và lịch đều.
- Hiếu động cao thích săn mồi, ban công và đồ chơi di động.

Mực chỉ giữ một vài thói quen nổi bật để hành vi dễ đọc. Mỗi cấp bond mở một hành vi riêng như mang bóng tới, ngủ cạnh người chơi, chờ ở cửa hoặc tự chọn góc nắng.

### Event thay cho checklist

Mỗi ngày chọn một event nhỏ từ trạng thái phòng và tính cách

- Mưa làm Mực sợ tiếng cửa sổ.
- Cá trong bể thu hút Mực khi đèn xanh bật.
- Một gói hàng tạo hộp giấy mới.
- Mực giấu bóng dưới gầm giường.
- Hàng xóm để lại đồ ăn và người chơi phải chọn chia hay giữ.

Event có 2–3 cách xử lý. Không có đáp án tốt tuyệt đối. Mục tiêu là tạo câu chuyện người chơi muốn kể lại.

### Co-op có vai trò

- Người A đọc tín hiệu và gọi hành động.
- Người B sắp đặt phòng, giữ đồ và chụp khoảnh khắc.
- Cả hai bỏ phiếu cho một event mỗi ngày.
- Mực nhớ người nào chơi, người nào cho ăn và người nào làm nó yên tâm.

Co-op nên giữ ở LAN hoặc relay được kiểm chứng. Không quảng bá online Internet khi chưa có kiểm thử hai máy.

## Roadmap làm lại

### Pass 1 · 1 tuần

- Onboarding ba bước gọi, vuốt, cho ăn.
- Bỏ khóa ngủ cứng. Cho phép ngủ sớm với cảnh báo ngắn.
- Gộp việc thành ý định. Việc phụ trở thành gợi ý.
- Đồng bộ prompt với mục tiêu thực tế.

### Pass 2 · 2 tuần

- Personality ẩn và preference log.
- Bond mở hành vi, không chỉ title.
- Nhật ký khoảnh khắc với ảnh, ngày và lý do đặc biệt.
- Room placement tối thiểu cho đệm, hộp giấy, đồ chơi và ánh sáng.

### Pass 3 · 2 tuần

- Event generator nhỏ theo ngày, giờ, thời tiết và tính cách.
- 7 ngày nội dung có nhánh nhẹ.
- Co-op role và shared memory.
- Photo album và recap cuối tuần.

### Pass 4 · Release candidate

- Fresh-save test với 5 người mới.
- Đo D1, D7, thời lượng phiên, event completion, ảnh được lưu và tỷ lệ mời co-op.
- Test hai máy, reconnect, save recovery, resolution sweep và GPU yếu.
- Gói sạch với giấy phép và tài liệu phát hành.

## Định hướng sản phẩm

Bản demo nên cho người chơi hoàn thành một ngày và phát hiện một thói quen riêng của Mực. Bản bán tiền nên mở tuần đầu, event, album và co-op. Không bán chỉ số, năng lượng hoặc quyền chăm sóc cơ bản.

## Kết luận

Không cần làm lại đồ họa. Cần làm lại lý do người chơi hành động. Từ checklist chăm mèo chuyển sang quan sát, thử nghiệm, sắp đặt và lưu ký ức. Đây là hướng có bản sắc hơn, tận dụng toàn bộ nền tảng hiện tại và tạo động lực quay lại tự nhiên.
