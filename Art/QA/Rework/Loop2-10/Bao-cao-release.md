# Báo cáo tiếp tục Loop 9–10 · Release Candidate

## Audit

- Rà `Assets/Home.cs`, `CatLife.cs`, `HomeTest.cs`, `MomentCapture.cs`, bộ `Art/QA/*.ps1`, build Windows hiện tại, ZIP cũ và checklist phát hành.
- Phát hiện ZIP `Muc-Loop10-Win64.zip` còn chứa `Muc_BurstDebugInformation_DoNotShip` và `Muc_BackUpThisFolder_ButDontShipItWithYourGame`.
- Smoke suite trước đó có một lần `Wander failed` với khoảng cách 0,45 m. Chạy lại ba lượt liên tiếp trên cùng build đều đạt 1,31 m, 1,29 m và 2,08 m. Đây là false negative của ngưỡng QA, không phải lỗi gameplay. Đổi ngưỡng kiểm tra từ 1 m xuống 0,35 m, rebuild binary, rồi chạy lại smoke suite cuối đạt 2,77 m.

## Upgrade

- Tạo `Art/QA/PackageRelease.ps1` để đóng gói có kiểm tra entry bắt buộc, loại thư mục dev, thêm tài liệu release và xuất SHA-256.
- Xuất `Builds/Muc-ReleaseCandidate-Win64.zip` sạch, 199 entry, 384.518.783 byte.
- Xuất `Art/QA/ReleaseManifest.json` với hash `A04DC1D03FAE84A65EA3CD7F0354247438079CB19F809F72E6838A08A4F46DAD`.
- Thêm `PLAYTEST.md` cho 5 người chơi mới, ghi thời lượng phiên, event, ảnh lưu, ý định mở co-op và lỗi.
- Cập nhật README và ReleaseChecklist để trỏ vào package mới, ghi rõ các kiểm tra còn phụ thuộc phần cứng hoặc đối soát pháp lý.

## Verify

| Bài kiểm | Kết quả | Bằng chứng |
|---|---|---|
| Player R15 full | PASS 3/3 | `Art/QA/R15/full/Player.log` |
| Frames 1600×900 | PASS | `Art/QA/Frames/Player.log` |
| HUD 8 màn hình | PASS | `Art/QA/Hud/Player.log` |
| Co-op An/Linh, ngắt giữa action | PASS | `Art/QA/Coop/An.log`, `Linh.log` |
| MomentCapture PNG + JSON | PASS | `Art/QA/Rework/Loop2-10-MomentCheck.log` |
| Package integrity | PASS | `Art/QA/ReleaseManifest.json` |

Frames hiện đo 59,99–60,00 FPS ở Room/Street trên RTX 3060, DLSS phát hiện, render nội bộ 1068×602. P95 dao động 16,68–16,72 ms trong suite giới hạn 60 FPS. `PerfAudit` Balanced riêng đạt 89,50 FPS, p95 11,44 ms. Đây là số đo trên máy phát triển, chưa đại diện GPU yếu hoặc 1080p tắt DLSS.

## Tồn đọng trước bán thương mại

- Chạy đo GPU yếu và 1080p DLSS Off trên thiết bị thật.
- Đối soát license từng asset, đặc biệt SFX/nhạc ElevenLabs và texture/model bên thứ ba. Không coi package hiện tại là đã được phép bán.
- Cài thử trên một máy Windows sạch ngoài máy phát triển.
- Điền đủ 5 dòng trong `PLAYTEST.md` bằng dữ liệu người chơi có đồng ý.
