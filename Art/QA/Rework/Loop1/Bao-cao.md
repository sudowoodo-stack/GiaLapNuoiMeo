# Mực · Đại tu lối chơi · Vòng 1/10

## 1. Kiểm tra ban đầu

Bản cũ dùng bốn bit thấp của `done` để mở giấc ngủ. `CanFeed` khóa bát buổi sáng và thao tác đổ hạt từng cộng độ no ngay, sau đó Mực có thể ăn lại từ cùng một bát. Gợi ý trên HUD dẫn người chơi theo một thứ tự cố định. Bản lưu JSON v3, căn phòng và bộ chuyển động cũ cần tiếp tục sử dụng được.

Đã đối chiếu `Assets/Home.unity`, `HomeRules.asset`, logic hành động, nhu cầu, HUD, đồng bộ hai người, lưu ngày và bộ QA. [Bản sao mã và LOD trước sửa](Before/) giữ các tệp gốc đã sao lưu.

## 2. Thay đổi

| Ý định | Phút / lượt | Giới hạn mỗi ngày | Hành động |
|---|---:|---:|---|
| An ủi | 8 | 4 | Vuốt, chạm chân hoặc lau lông |
| Chơi | 12 | 6 | Bóng hoặc chuột vải |
| Khám phá | 20 | 3 | Hướng Mực tới bể cá hoặc cửa sổ tùy rèm và lần khám phá |
| Ăn | 5 | 4 | Đổ hạt vào bát trống. Khi ăn xong Mực mới no |
| Nghỉ | 25 | 2 | Nghỉ cùng nhau hoặc ngắm Mực ngủ |
| Để Mực tự quyết | 15 | 4 | Mực tự chọn theo trạng thái hiện tại |

**Tab** mở sáu lựa chọn, chi phí và số lượt còn lại. Với An ủi, Chơi và Ăn, chọn trong Tab để xem cách thực hiện, hoàn thành thao tác mới mất lượt. Ba lựa chọn còn lại có hiệu lực ngay. **V** để Mực tự quyết. Cà phê, chăm cá, tưới cây và các hoạt động lấy dấu đều tùy chọn.

**R** bật cảnh báo theo tình trạng của Mực. Bấm lại trong 5 giây để ngủ tới 07:00, kể cả khi đang ở ngoài phố. Có thể bắt đầu từ giường bằng phím E. Không cần làm hết việc hay còn lượt Nghỉ. Bữa ăn, nước, vệ sinh và việc bỏ ca tác động tới sáng hôm sau. Thói quen ảnh hưởng giờ thức và điều Mực muốn làm.

**Dữ liệu lưu** giữ định dạng JSON v3, ghi tệp tạm rồi thay thế và giữ bản dự phòng. Khi chuyển bản cũ, giữ thời gian và trạng thái đã ăn, tránh cộng thêm một bữa. Chủ phòng quyết định chi phí và đồng bộ kết quả. QA chạy bằng `-checkHome` và dùng tệp tạm riêng cho kiểm tra lưu.

### Tệp tác động

- Tạo `Assets/DayRhythm.cs`, `Assets/Intents.cs`, `Assets/IntentTest.cs` và các `.meta` đi kèm, `Art/QA/Intents.ps1`.
- Sửa trong `Assets/` gồm `Home.cs`, `Hud.cs`, `CatLife.cs`, `CatNeeds.cs`, `Hunt.cs`, `Outing.cs`, `Inventory.cs`, `DaySave.cs`, `Together.cs`, `HomeTest.cs`, `PairTest.cs`, `Editor/HomeCheck.cs` và `Editor/SaveCheck.cs`. Cập nhật [hướng dẫn chơi](../../../../README.md).
- Sửa `Art/Cat/lod.py`. Giữ dải lông chứa mặt đầu tiên của từng vật liệu, tái xuất `Assets/Models/{Cat,Walk,Nap}Mid.fbx`. Lần build đầu phát hiện 6 phần lệch thứ tự. Bản cuối đã khôi phục kiểm tra nghiêm ngặt trong `Apartment.cs`. [Blender](lod-out.log) kiểm tra 11 phần, khớp vật liệu, blendshape, kích thước và biến đổi. Giữ nguyên ba FBX chi tiết cao.
- Unity dựng lại `Assets/Home.unity`, vật liệu, ánh sáng và ảnh xem trước bằng `Apartment.Build`. Bản chạy gồm [Build/Muc.exe](../../../../Build/Muc.exe) và các tệp bên cạnh. ZIP cũ chưa cập nhật.

## 3. Kiểm chứng

[Unity build](Build.log) thành công trên Windows x64, Mono, Direct3D 11. `HomeCheck` kiểm tra 385 đối tượng, 118 tham chiếu, 332 renderer. Kiểm tra giới hạn và làm mới lượt cho cả 6 ý định. `SaveCheck` qua 16 tổ hợp cờ cũ, đọc ghi, giới hạn thời gian vắng mặt, khôi phục .bak khi dữ liệu lỗi và từ chối ghi đè bản lưu phiên bản mới hơn. [Kiểm tra tĩnh](References.json) quét 1.146 tệp, 0 lỗi, 0 cảnh báo.

### Ba cách chơi từ cùng trạng thái đầu

Dùng [kịch bản kiểm tra trong bản Windows](Intents.log). Mỗi lộ trình bắt đầu sáng ngày 1, kiểm tra lần nhấn đầu chưa chuyển ngày và kết thúc lúc 07:00 ngày 2. Các số dưới đây là thang 0–100. Độ đói càng thấp càng tốt.

| Cách chơi | Đói | Tâm trạng | Vệ sinh | Ý định sáng hôm sau | Lưu rồi đọc lại |
|---|---:|---:|---:|---|---|
| Làm tại nhà, vuốt ve, cho ăn, thay nước, dọn cát | 18 | 87 | 95 | An ủi | Đạt |
| Làm tại nhà, ăn tối, thử game trên PC, bỏ qua chăm sóc | 72 | 54 | 68 | Tự quyết | Đạt |
| Ngủ luôn từ sáng | 72 | 58 | 68 | Nghỉ | Đạt |

Hai lộ trình cuối có cùng mức đói và vệ sinh, khác 4 điểm tâm trạng và ý định sáng. Bài thử kiểm tra dữ liệu ý định sau khi ngủ. Chưa đo hành vi thức dậy của cả ba lộ trình bằng người chơi thật.

[Hai ngày liên tiếp](Play.log) đạt 22 hành động, 52 ảnh mới, hai lần ăn, hai lần uống, thang máy, đi phố, cửa hàng, chống mua trùng, gọi mèo và chuyển sang ngày 3. Mực tự đi 1,88 m trong đoạn quan sát 24 giây mô phỏng. Lần chạy đầu đã phát hiện phép thử cũ kỳ vọng 07:27 sau khi ngắm Mực ngủ. Đã kiểm tra lại cùng thời điểm xuất phát, kết quả 07:52 khớp chi phí 25 phút.

![Một ngày cùng Mực](Ngay-dau.jpg)

[HUD](Hud.log) đạt 8/8 ảnh ở 1600×900, gồm [sáu lựa chọn trong Tab](Bag.png), canh nhịp lau lông và bắt đủ ba lần. Lần đầu Python mặc định thiếu Pillow. Lần chạy lại bằng `uv run --offline --with pillow python Art/QA/Hud.py` đã đạt. Xem [ảnh tổng hợp](HUD.jpg) và [thứ tự kiểm tra](Suite.txt).

Hai tiến trình [An](An.log) và [Linh](Linh.log) cùng máy qua 127.0.0.1 đã đạt. Kiểm tra gồm thức dậy, gọi mèo, chăm chung, từ chối thao tác tranh chấp, đèn, mua cam, trở về và ngắt kết nối giữa thao tác. Chưa kiểm tra qua Internet.

### Hiệu năng

RTX 3060, đầu ra 1600×900, giới hạn 60 FPS. [Frames](Frames.log) bật độ phân giải động, nhận DLSS và render nội bộ 1068×602. Mỗi cấu hình đo 3 lượt × 80 khung hình.

| Cảnh | Chế độ | FPS qua ba lượt | p95 cao nhất |
|---|---|---:|---:|
| Phòng | Chi tiết cao | 59,99–60,01 | 16,74 ms |
| Phòng | Cân bằng | 60,00 | 16,70 ms |
| Phố | Chi tiết cao | 59,94–60,00 | 16,71 ms |
| Phố | Cân bằng | 60,00 | 16,75 ms |

[PerfAudit](Perf.log) đo riêng 120 khung hình, quy đổi thời gian trung vị thành 60,00 FPS, p95 đạt 24,86 ms. Hai bài đo dùng cách render khác nhau. Chưa thể cam kết mỗi khung hình dưới 16,67 ms. Chưa đo 1080p tắt DLSS hoặc GPU yếu. [Lần đo đầu](Perf-first.log) khi còn dùng mesh chi tiết cao thay cho sáu phần LOD lỗi chỉ đạt 33,78 FPS, p95 30,85 ms. Chưa tách riêng ảnh hưởng của cache.

## 4. Điểm còn lại

- Project đã đổi từ Unity 6000.3.29f1 sang 6000.6.10f1, HDRP 17.6.0 trong quá trình xử lý lỗi Package Manager. Đây là thay đổi ngoài yêu cầu gameplay. Đã cập nhật `ProjectSettings/ProjectVersion.txt`, `Packages/manifest.json` và `Packages/packages-lock.json`, bỏ gói MCP thử nghiệm `com.coplaydev.unity-mcp` và `com.besty.unity-skills` khỏi manifest. [Lỗi giải quyết gói](../../../../Logs/loop1_compile.log) và [thiếu UnitySkills.Editor.asmdef](../../../../Logs/loop1_compile_6006.log). Chưa kiểm tra tương thích ngược của project trên Editor cũ.
- Không thấy lỗi biên dịch C#, ngoại lệ runtime hoặc thiếu tham chiếu trong bản cuối. Còn cảnh báo API cũ ở `PerfAudit.cs` và `Apartment.cs`, HDRP đăng ký hệ thống phản xạ hai lần và một dòng `Look rotation viewing vector is zero` trong Play. Chưa định vị được nguồn dòng cảnh báo xoay. Không làm gián đoạn kịch bản.
- HUD còn nhiều phím cùng lúc, khi thu phóng dải R/V che một phần thân mèo. Bước kế tiếp là Vòng 2 về hướng dẫn và camera, chờ xác nhận trước khi bắt đầu.
