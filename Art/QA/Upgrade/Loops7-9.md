# Audit Loops 7–9 · Co-op, hiệu năng, phát hành

Ngày audit: 2026-12-28. Unity `6000.6.10f1`, Windows x64, HDRP 17.6.0.

## Loop 7 · Co-op security và transport

- `Assets/PairLink.cs` dùng TCP một peer, `NoDelay`, giới hạn frame 4096 byte, queue 128, timeout handshake 8 s và watchdog 12 s.
- Handshake dùng HMAC-SHA256 với room code 128-bit, nonce hai chiều, transcript purpose và `FixedTimeEquals`. Frame có sequence tăng dần, HMAC riêng chiều gửi/nhận, heartbeat rỗng mỗi 3 s.
- Parser `Home.Valid` giới hạn protocol, role, vị trí, góc, cờ, phút, inventory/state và action ID. Gói tranh chấp bị từ chối. Queue flood đóng kết nối.
- `Art/QA/Coop.ps1` kiểm An/Linh, shared care/meal, shop, home, disconnect giữa action, action rejection. Log cũ đạt `PAIR passed An` và `PAIR passed Linh`.

Giới hạn thiết kế cần giữ rõ. Payload hiện **xác thực nhưng không mã hóa**. Không gửi password, token cửa hàng hoặc dữ liệu cá nhân qua PairLink. Nếu cần chống nghe lén Internet, thay transport bằng Unity Relay/DTLS hoặc TLS có chứng thư pinning. Chưa triển khai vì repo thiếu SDK Relay, project ID và credentials.

## Loop 8 · Performance và low-end hooks

- `Assets/PerfAudit.cs` chạy route Home ở Balanced, uncapped, warm-up 120 frame rồi đo 120 frame. Ghi FPS median, p95 frame time, heap, allocation delta, renderer count, probe size tại `Art/QA/Perf/Loop19.txt`.
- `Art/QA/11-20/Perf20.txt` vẫn là route cũ. Build mới có thêm `FrameBudget` native 1080p, đo 12 mẫu Room/Street ở 1920×1080 với dynamic resolution tắt.
- `FrameBudget.cs` có route Room/Street, Original/Balanced, 6 lượt và báo DLSS/render resolution. Native1080 đạt trên RTX 3060, chưa đại diện GPU yếu.

Thiết kế còn thiếu do không có thiết bị mục tiêu. Cần chạy bản release-like trên GPU tích hợp hoặc GPU yếu, 1080p, DLSS disabled, ba lần mỗi route. Chốt p95 <16,67 ms chỉ sau khi có CPU/GPU frame timing thực, vì `PerfAudit` hiện đo wall-clock phía coroutine và không tách GPU.

## Loop 9 · Monetization, release, legal

- `Art/QA/PackageRelease.ps1` loại `Muc_BurstDebugInformation_DoNotShip` và `Muc_BackUpThisFolder_ButDontShipItWithYourGame`, kiểm entry bắt buộc, tạo ZIP, SHA-256 và `Art/QA/ReleaseManifest.json`.
- Manifest hiện tại ghi archive 199 entries, 384521257 bytes, SHA-256 `FAB27DAF3F7755B7FE31665BA20B27A5AA9401B2B19EB30C1E82BB3F3693C4D4`.
- `EULA.md`, `Third-Party-Notices.md`, `PLAYTEST.md`, `ReleaseChecklist.md` được đóng gói. `Art/QA/AssetLicenseManifest.csv` vẫn yêu cầu xác nhận chủ sở hữu/điều khoản trước khi bán.
- Chưa thêm quảng cáo, IAP, cloud save hoặc store SDK. Đây là chủ ý. Cần store account, product IDs, privacy policy URL, tax setup và SDK credentials trước khi triển khai. Không nên giả lập giao dịch trong build phát hành.
- Còn thiếu test cài sạch trên máy Windows ngoài máy phát triển. Chạy installer/ZIP trên VM sạch, kiểm lần mở đầu, firewall prompt, save path và uninstall trước release.

## Thay đổi và kiểm tra

- Together kiểm vai trò và chiều yêu cầu/đáp ứng trên mọi loại gói.
- PerfAudit tính p95 theo nearest rank, mẫu 114/120.
- Chạy `powershell -File Art/QA/Frames.ps1 -Native1080` trên build mới. Ghi riêng `Art/QA/Native1080`, xác minh tắt dynamic resolution và đủ 12 kết quả 1920×1080. Room Original có một lượt 59,64 FPS và p95 17,93 ms. Các lượt còn lại nằm quanh 60 FPS, p95 16,68–16,70 ms.
- Co-op lần đầu sau merge bị từ chối do điều kiện role đảo chiều. Đã sửa chiều kiểm tra host/guest, rebuild và `Coop.ps1` pass cho An/Linh.

## Backup

Các file phụ trợ trước audit lưu tại `Art/QA/Loops7-9-backup-20261228-091113/`.

## Kết luận

Co-op localhost đã có xác thực frame và kiểm mất kết nối. Release packaging có hash và loại dev artifacts. Perf hooks đủ cho regression smoke, chưa đủ để tuyên bố low-end hoặc p95 mọi cấu hình. Monetization/store/legal còn ở mức checklist vì thiếu credentials và bằng chứng license.

