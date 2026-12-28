# Loops 1–3

- Loop 1: thêm `TelemetryEvent` với name/day/minute/source/payload. `EventGenerator.Telemetry` phát event khi đúng ngày/phút.
- Loop 2: `GenerateWeek(firstDay)` tạo đúng 7 event, seed cố định, giới hạn 07:00–21:59; danh sách read-only qua `Events`.
- Loop 3: `RoomPlacement.Apply()` đặt item theo slot runtime, bỏ qua null, giới hạn số lượng bằng `Min`.
- Không thay đổi save v3. `Home.Start/Update` đã gọi runtime hook, tự thêm `EventGenerator`, ghi telemetry JSONL local và chống phát lặp cùng ngày/phút. `RoomPlacement` tự bind `Slot_*` và `Item_*` khi có trong hierarchy. Scene hiện chưa có slot/item marker nên placement API chưa tạo ra bố cục mới trong gameplay.
- Static audit: Unity 6000.6.10f1, source dùng C# target-typed new và partial Home. Checker skill không tìm thấy trong user skill root.

## Wiring update
- Home.Start/Update gọi InitLoopRuntime/TickLoopRuntime; tự thêm EventGenerator, sinh tuần ở Awake, ghi JSONL local vào persistentDataPath/telemetry.local.jsonl.
- Editor menu Tools/QA/Check Loops 1-3 assert 7 events.
- RoomPlacement serialized slots/items, no-op an toàn; gắn component qua Inspector.

- Đã chống ghi lặp cùng ngày/phút bằng emission key.

## Verify cập nhật

- Unity build Windows thành công bằng `Logs/upgrade10_rebuild.log`.
- `LoopRuntimeCheck` assert đủ 7 event.
- Room placement không làm hỏng scene khi thiếu marker. Cần thêm marker và UI thao tác ở Loop 3 hoàn thiện.
