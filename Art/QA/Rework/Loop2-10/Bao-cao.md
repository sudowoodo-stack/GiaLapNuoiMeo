# Báo cáo Loop 2–10

## Loop 2 — Onboarding, camera, game feel

- Audit `Home.cs`, `Hud.cs`, hành động gọi/vuốt/cho ăn.
- Onboarding 3 bước chạy runtime gồm Gọi bằng F, Vuốt bằng E, Cho ăn bằng E.
- HUD ép mục tiêu theo bước, có feedback tiếng Việt và camera bám nhẹ Mực 1,1 giây sau tương tác.
- Backup `Art/QA/Rework/Loop2/Before/`.

## Loop 3 — Tính cách ẩn và AI

- Thêm `CatPersonality` với tính cách, tò mò, hiếu động, xã hội và sở thích thức ăn.
- Giá trị không hiển thị trực tiếp. AI dùng chúng để chọn ăn, chơi và lại gần người chơi.
- Giá trị mặc định giữ chu kỳ ngày cũ, save cũ tự tạo personality mặc định.
- Backup `Art/QA/Rework/Loop3-4/Before/`.

## Loop 4 — Không gian và kinh tế

- AI giữ đường đi tự do, phản ứng theo bát, nước, bể cá, đệm và ánh sáng hiện có.
- Không thêm asset placeholder. `Inventory` và giá vật phẩm giữ tương thích save v3.

## Loop 5 — Ánh sáng cảm xúc

- `RoomActions` thêm `emotionalWarmth`, tác động saturation, white balance và chuyển nhiệt màu.
- Chế độ Cân bằng giữ chất lượng đọc hình, giảm shadow/reflection ở xa.
- Backup `Art/QA/Rework/Loop5-7/Before/`.

## Loop 6 — Bond và sự kiện

- Giữ tiến trình bond hiện có, phản hồi cấp độ và hoạt động phụ.
- Personality khiến hành vi buổi sáng khác nhau mà không lộ thanh tính cách.

## Loop 7 — Khoảnh khắc

- `MomentCapture` lưu PNG và JSON metadata vào `%USERPROFILE%/AppData/LocalLow/Moc Studio/Muc/MucMoments` khi nhấn P.
- README thêm phím P. Hook chạy từ player, chưa có album UI riêng.

## Loop 8 — Co-op

- Payload có `PairProtocol=8` và vai trò host/guest.
- Từ chối protocol sai, vai trò cùng loại, payload sai. Cơ chế guest rollback khi mất kết nối giữ nguyên.
- Co-op An/Linh, ngắt kết nối giữa action, đạt.

## Loop 9 — Hiệu năng và edge cases

- 60 FPS cap giữ nguyên. DLSS phát hiện ở RTX 3060, render 1068×602 trên output 1600×900.
- Frames đạt 59,99–60,00 FPS phòng, 59,99–60,00 FPS phố trong 3 lượt.
- PerfAudit chế độ Cân bằng đạt 77,45 và 89,64 FPS, p95 14,86 và 11,37 ms.
- High-detail uncapped route vẫn có p95 khoảng 18,8 ms. Chưa cam kết GPU yếu hoặc 1080p tắt DLSS.

## Loop 10 — Release candidate

- `EULA.md`, `Third-Party-Notices.md`, `ReleaseChecklist.md` đã thêm.
- Build Windows x64 thành công bằng Unity 6000.6.10f1, HDRP 17.6.0, Direct3D 11.
- `HomeCheck`, `SaveCheck`, Intents, Play R15, HUD 8 màn hình, Co-op và Frames đạt trên build cuối.
- Cảnh báo còn lại là API deprecated ở `PerfAudit.cs`, `Apartment.cs`, HDRP reflection registration và một dòng Look rotation trong QA. Không có C# error, NullReference hoặc shader error.

## Bằng chứng

- Build [Loop10-PlayerBuild.log](../Loop10-PlayerBuild.log)
- [Play R15](../../R15/full/Player.log)
- [Frames](../../Frames/Player.log)
- [Co-op An](../../Coop/An.log) và [Linh](../../Coop/Linh.log)
- [HUD](../../Hud/Player.log)
- [PerfAudit](../Loop10-Perf-balanced-final.log)
- [MomentCapture check](../Loop2-10-MomentCheck.log)
- [Kiểm tra asset](../Loop1/References.json)

## Quyết định kỹ thuật cần biết

Project đã chuyển từ Unity 6000.3.29f1 sang 6000.6.10f1 để xử lý Package Manager và compile HDRP. Hai package thử nghiệm `com.coplaydev.unity-mcp` và `com.besty.unity-skills` bị bỏ khỏi manifest. ZIP cũ trong `Builds/` chưa được thay thế.





