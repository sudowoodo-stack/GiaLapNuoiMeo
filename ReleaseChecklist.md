# Release candidate checklist

## Build

- [x] Scene `Assets/Home.unity` là scene đầu.
- [x] Windows x64 build thành công bằng `Apartment.Build`.
- [x] C# compile sạch, `HomeCheck` và `SaveCheck` đạt.
- [x] Build chạy được từ `Build/Muc.exe`.
- [x] Tệp debug Burst và `Muc_BackUpThisFolder_ButDontShipItWithYourGame` không đưa vào gói phát hành. `Builds/Muc-ReleaseCandidate-Win64.zip` có manifest SHA-256 tại `Art/QA/ReleaseManifest.json`.

## Gameplay

- [x] Ba lộ trình ngày đầu cho kết quả khác nhau.
- [x] Ngủ sớm có cảnh báo và hậu quả.
- [x] Mực tự đi tới bát, bát nước và đi dạo.
- [x] HUD 1600×900 đạt 8 màn hình.
- [x] Co-op An/Linh đạt kiểm tra hai tiến trình và mất kết nối giữa thao tác.

## Hiệu năng

- [x] Giới hạn 60 FPS.
- [x] DLSS phát hiện trên RTX 3060, render nội bộ 1068×602 ở output 1600×900.
- [ ] Đo GPU yếu và 1080p khi DLSS tắt. Chưa có thiết bị GPU yếu trong môi trường hiện tại.
- [ ] Chốt p95 < 16,67 ms ở mọi cấu hình. Build hiện đạt 60 FPS ở route phòng/phố smoke, nhưng PerfAudit không đủ bằng chứng cho mọi GPU.

## Pháp lý

- [x] `EULA.md`.
- [x] `Third-Party-Notices.md`.
- [ ] Đối soát license từng asset trước khi bán. `Third-Party-Notices.md` đang đánh dấu các nguồn cần chủ sở hữu xác nhận.
- [ ] Test cài sạch trên máy Windows ngoài máy phát triển.

## Playtest

- [x] Mẫu đo 5 người chơi mới tại `PLAYTEST.md`.
- [x] Package script kiểm tra entry bắt buộc và loại thư mục dev.
- [x] Manifest sơ bộ asset tại `Art/QA/AssetLicenseManifest.csv`.

