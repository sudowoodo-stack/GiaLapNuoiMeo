# Mực · kế hoạch nâng cấp toàn game trong 10 loop

## Mục tiêu phiên bản

Đưa bản vertical slice 6,9/10 thành bản premium playtest có retention rõ, hành vi mèo đáng tin, UX tiếp cận được và bằng chứng phát hành đủ để bán sau khi hoàn tất kiểm tra pháp lý.

## Cổng chất lượng chung

- Mỗi loop có audit, thay đổi, verify và báo cáo riêng.
- Không phá save JSON v3. Trường mới phải có giá trị mặc định khi nạp save cũ.
- Không thêm asset placeholder. Thiếu asset thì dùng hook rõ ràng, ghi blocker.
- Không nhận pass nếu có compile error, exception, shader error, rendering stopped hoặc save hỏng.
- Cuối mỗi loop chạy smoke tối thiểu gồm R15, HUD, Frames và Co-op khi phạm vi có ảnh hưởng.

## Lộ trình và phân công

| Loop | Trọng tâm | Owner | Đầu ra bắt buộc | Cổng pass |
|---:|---|---|---|---|
| 1 | Baseline và đo lường | Lead | Product events, performance budget, QA matrix | Build hiện tại được đóng băng, log có session, action, save, FPS |
| 2 | Event Generator 7 ngày | Gameplay | Event data, điều kiện, 2–3 lựa chọn, save v3 migration | 7 ngày không lặp cứng, mọi nhánh reload đúng |
| 3 | Room Placement | Gameplay | Di chuyển 6 nhóm đồ, persistence, AI destination hooks | Mở rèm, bể cá, hộp và đệm đổi hành vi mèo |
| 4 | Fidelity mèo | Character | Fur LOD, facial blend, chuyển idle/walk/sit, tail follow-through | Không spike khi chạy, LOD tương thích, biểu cảm đọc được |
| 5 | Tương tác tay và game feel | Character | Pour, feed, litter, brush, timing, tactile SFX | Không xuyên vật, phản hồi dưới 100 ms, co-op không lệch trạng thái |
| 6 | UX và accessibility | Character | Remap, gamepad, subtitle, scale, colorblind, onboarding | Người mới hoàn thành ngày đầu không cần README |
| 7 | Co-op có vai trò | Network | Role capability, event vote, reconnect, transport seam | Mất mạng không mất save, dữ liệu xác thực, 2 client pass |
| 8 | Progression và economy | Network | Bond behavior unlock, wallet dài hạn, shop catalog, offer hooks | Không reset vô nghĩa, giá và phần thưởng có sink rõ |
| 9 | Performance và reliability | Tech | 1080p DLSS Off, GPU profile, memory, save crash recovery | P95 mục tiêu theo tier, 0 crash, resolution sweep pass |
| 10 | Release và kiếm tiền | Lead | Playtest 5 người, package, legal ledger, store-ready funnel | RC cài máy sạch, license đủ, quyết định premium/demo rõ |

## Phân ranh agent

### Gameplay agent

Phụ trách Loop 1–3. Được sửa `EventGenerator`, `RoomPlacement`, data assets và test. Không sửa trực tiếp `Home.cs` nếu chưa có interface nhỏ được review.

### Character and UX agent

Phụ trách Loop 4–6. Được sửa `CatLife`, `CatGames`, animation/config và lớp input/accessibility riêng. Giữ LOD và action names hiện có.

### Tech and release agent

Phụ trách Loop 7–9. Được sửa transport seam, QA scripts, profiling, save recovery tests và release docs. Không đổi gameplay economy trong nhánh này.

### Lead integration

Tích hợp Loop 10, xử lý conflict, chạy build Windows, smoke suite, package hash và báo cáo tổng kết.

## Thứ tự triển khai

1. Freeze baseline và copy report hiện tại.
2. Chốt data contracts cho event, placement, telemetry trước khi nối vào `Home`.
3. Merge từng nhánh theo thứ tự Gameplay, Character/UX, Tech/Release.
4. Sau mỗi merge chạy compile và smoke tối thiểu.
5. Chỉ mở store packaging sau khi license ledger, clean install và playtest đạt.

## Tiêu chí kết thúc 10 loop

- Core loop có ít nhất 7 ngày nội dung phân nhánh.
- Mèo có hành vi tự do, biểu cảm và fur LOD ổn định ở khoảng cách gần.
- Người chơi có thể remap input và chơi bằng gamepad.
- Co-op reconnect an toàn, không ghi save khách lên chủ.
- Có dữ liệu playtest 5 người, không để bảng trống.
- Có benchmark GPU yếu và 1080p DLSS Off.
- Có license evidence cho mọi asset phân phối.
- Có package RC, hash, clean-install record và quyết định monetization.

## Trạng thái sau pass đầu

- Loop 1 PASS một phần. Event telemetry local, JSONL và editor checker đã có. Chưa có dashboard sản phẩm.
- Loop 2 PASS kỹ thuật. Sinh tuần 7 ngày có seed, chống phát lặp. Nội dung mới chưa điều hướng hành vi mèo.
- Loop 3 CHƯA ĐẠT. `RoomPlacement` có API và marker hook, scene chưa có marker hoặc UI kéo thả.
- Loop 4–5 PASS hook. Reduced motion, idle breathing, head/tail dampening giữ LOD cũ. Fur grooming mới chưa hoàn tất.
- Loop 6 PASS hook. F7/F8/F9, chuột và JoystickButton0 hoạt động. Remap controller đầy đủ còn thiếu.
- Loop 7 PASS sau sửa regression role. Co-op localhost và disconnect test đạt.
- Loop 8 PASS trên RTX 3060. Native1080 đạt 12 mẫu. GPU yếu chưa kiểm.
- Loop 9 CHƯA ĐẠT thương mại. Package/legal hook có, store SDK, privacy, license evidence và clean install còn thiếu.
- Loop 10 CHƯA ĐẠT. Cần playtest thật 5 người và quyết định premium/demo trước khi chốt release.
