# R15 · Mực theo bốn ảnh gia đình

Unity 6000.3.29f1, Windows x64, Direct3D 11, RTX 3060. `Apartment.Build` tạo lại cảnh và bản chơi sau khi thay sáu FBX của Mực. Cả ba bài kiểm tra đã chạy lại trên bản này.

[Cận mặt](../../Studio/Muc_Look.png) · [Mực kêu](../../Studio/Muc_Meow.png) · [Mực trong game](../../Muc.png) · [Chạm chân](full/Paw.png) · [Tự đi](full/Walk.png) · [Nhảy khỏi giường](full/Hop.png)

Ảnh 1 và 2 dùng để chỉnh dáng tai, mắt vàng ô-liu, mũi đen, đốm trắng lệch môi, ria và ngực. Ảnh 3 bổ sung đường trắng dưới cằm và bàn chân. Ảnh 4 cho hướng lông gáy, lưng đen ánh nâu và đuôi. Kích thước dựa trên rig cũ. Các phần bị tay che cùng hình dạng đuôi khi duỗi được ước lượng.

Trong Blender, `Char_Muc` giữ bảy mesh ban đầu, thêm lông tơ và khoang miệng. `Muc_Rig` có 45 xương, 4 chân IK, 8 đốt đuôi, 9 điều khiển biểu cảm và 5 Action ở 30 FPS. Bản studio ghép cùng `Char_An`, `Char_Linh` và `Studio` gồm camera 85 mm, Key, Fill, Rim và phông xám. Hai nhân vật MPFB ở tư thế A, chưa rig. Game tiếp tục dùng rig nhân vật, lông dạng dải và chuyển động riêng của Unity.

## LOD

Mesh ngủ gắn trực tiếp lên gốc FBX. Tên gốc đổi từ Nap sang NapMid nên cần lấy renderer duy nhất. Các bộ phận con của mèo ngồi và mèo đi vẫn đối chiếu tên.

Lượt đầu hoàn thành lịch nhưng log có 209 dòng `Rendering stopped` do đổi mesh khác số đỉnh trên cùng SkinnedMeshRenderer. Mỗi mức chi tiết của phần có blend shape nay có renderer riêng, chung transform và đồng bộ trọng số. Ba script QA đều báo lỗi nếu Unity ngừng vẽ.

## Hiệu năng sau sửa

Player chạy ẩn bằng `Frames.ps1`. RenderTexture 1600 × 900, DLSS được nhận, độ phân giải nội bộ 1068 × 602. Giới hạn 60 FPS, tắt VSync. Mỗi cấu hình đo 3 lượt xen kẽ, mỗi lượt bỏ 30 khung đầu rồi đo thời gian thực của 80 khung. Chụp ảnh sau khi đo. Kết quả không tính chi phí hiển thị cửa sổ.

| Cảnh | HDRP | FPS trung bình từng lượt | p95 từng lượt (ms) |
|---|---|---|---|
| Phòng | Gốc | 58,16 / 51,57 / 48,58 | 19,18 / 22,43 / 24,98 |
| Phòng | Balanced | 50,91 / 58,82 / 56,55 | 22,38 / 16,72 / 16,72 |
| Phố | Gốc | 60,00 / 60,00 / 60,00 | 16,73 / 16,74 / 16,70 |
| Phố | Balanced | 60,00 / 60,00 / 60,00 | 16,71 / 16,69 / 16,75 |

Giữ HDRP gốc để bảo toàn ánh sáng hắt và phản xạ. Tắt SSGI và SSR giúp hai trong ba lượt nhanh hơn. Cả hai chế độ đều chưa giữ ổn định 60 FPS trong phòng. [Log đo khung hình](../Frames/Player.log)

## Kết quả chơi thử

- [Lượt chơi đầy đủ](full/Player.log) đạt. Hoàn thành 22 thao tác trong hai ngày, sang ngày 3 lúc 07:00. Thang máy đi đủ hai chiều, mua sắm còn 3.000 đồng. Mực thức dậy, nhảy khỏi giường, đi 2,19 m.
- `Coop.ps1` đạt ở cả An và Linh. Đồng bộ cho ăn, nước uống, đèn, đi phố mua cam còn 68.000 đồng và về nhà. Chủ phòng từ chối thao tác trùng. Thử ngắt kết nối trong lúc bật đèn thành công.
- Không còn dòng `Rendering stopped` trong log đo khung hình, lượt chơi đầy đủ và cả hai phiên co-op. Đã xem ảnh Walk, Roam, Hop và Paw.
