# Loop 10 · tích hợp và kiểm tra toàn game

## Audit

Đã rà các nhánh Gameplay, Character/UX, Tech/Release cùng `Home.cs`, save v3, co-op, QA scripts và build Windows.

## Upgrade

- Giữ `EventGenerator`, telemetry JSONL local, reduced motion, high contrast, care-key remap, native1080 benchmark và role validation.
- Sửa regression host/guest role sau merge.
- Sửa `RoomPlacement` để tự bind marker cả khi `Awake` chưa chạy trong editor.
- Thêm editor checker cho 7 event và placement.
- Đóng gói lại RC sau build cuối.

## Verify

- Unity build `Logs/upgrade10_rebuild4.log` PASS.
- `LoopRuntimeCheck` PASS tại `Logs/loop123_check2.log`.
- R15 full PASS, kết thúc `MUC routine True`.
- Frames 1600×900 PASS, DLSS detected, 59,99–60 FPS trên RTX 3060.
- Native1080 PASS đủ 12 mẫu, dynamic resolution tắt. Một lượt Room Original đạt 59,64 FPS và p95 17,93 ms.
- HUD Menu, Care, Zoom, Bag, Journal, Timing, Hunt, Shop PASS.
- Co-op An/Linh PASS sau sửa role, gồm disconnect giữa action.
- Package 199 entries, SHA-256 `FAB27DAF3F7755B7FE31665BA20B27A5AA9401B2B19EB30C1E82BB3F3693C4D4`.

## Chưa đóng

- Loop 3 chưa có marker/UI placement trong scene.
- Event chưa tác động trực tiếp đến AI hoặc nhánh nội dung.
- GPU yếu, clean install, license evidence và playtest 5 người còn thiếu.
- Store SDK, privacy policy, analytics và monetization chưa triển khai.
