# Kế hoạch chung cho hình, âm thanh và các lần xem thử

Áp dụng cho cả ảnh có sẵn và phim từ ý tưởng. Agent tự lập trước khi viết scene. Giữ 12 tầng của Prompt.md. Ba đoạn dưới đây mô tả hình và âm thanh của phim. Khi cần Google Flow, chỉ đưa động tác, góc máy và chi tiết hình cần thiết vào [prompt chung cho các ô](google-flow.md).

* Tầng 6–9, integrated_multimodal_description. Ghi mốc cắt tuyệt đối, mã nhân vật, hướng máy, chân trụ, thời điểm tiếp xúc, phản ứng của vật và âm thanh tại chỗ.
* Tầng 10, overall_soundscape. Phân biệt tiếng nền với tiếng tiếp xúc. Ghi vị trí, độ vang, chuyển trong/ngoài và đoạn cần im lặng.
* Tầng 10, non_diegetic_music. Ghi ý đồ, nguồn được phép, khoảng nhường cho tiếng động. Dùng N/A nếu im lặng. Không tự thêm nhạc vào dự án im lặng.

## Dữ liệu
Đoạn minh họa chỉ mô tả đồng hồ. Khi chạy thật, thêm id, image, grid cho từng cảnh và các trường bắt buộc theo [Workflow 3](workflow3.md). Mốc tính bằng giây từ đầu phim, mỗi cảnh bắt đầu ở cuối cảnh trước. Actor phải có trong actors. Không cần actor cho thời tiết. Khi không có tiếp xúc, dùng events rỗng.
```json
{
 "workflow":3,
 "timeline":{"duration":5,
 "bank":{
   "L":{"source":"approved costume sheet","lock":"áo mận, đèn tay phải"},
   "walk":{"source":"profile lamp","lock":"giữ nhịp chân"},
   "hall":{"source":"approved plate","lock":"cột gỗ cố định, mưa ngoài hiên"},
   "light":{"source":"lamp study","lock":"phản chiếu dưới đèn"},
   "style":{"source":"night gallery","lock":"nền lam, một điểm vàng"}
 },
 "shots":[
 {"end":3,"refs":["L","hall","walk","style","light"],"action":"đi qua cột","ambience":"mưa xa","music":"N/A",
 "events":[{"id":"step1","at":1.25,"actor":"L","anchor":"right heel on tile","effects":["contact shadow","splash"],"sound":"footstep","delay_ms":0}]},
 {"end":5,"refs":["L","hall","walk","style","light"],"action":"nâng đèn khi đi","ambience":"mưa xa","music":"N/A",
 "events":[{"id":"raise","at":3.5,"actor":"L","anchor":"wrist","effects":["lamp","reflection"],"sound":"N/A"}]}
 ]}}
```
Tái dùng mã giữa các cảnh. Thêm file tương đối trong mục bank để kiểm tra tệp thật. Ghi thay đổi có chủ đích bằng mã mới. Tầng 11 so hai phía mỗi điểm cắt với mẫu nhân vật, môi trường, ánh sáng, chuyển động và phong cách.

Trong scene.py đọc plan một lần. Dùng from videoart.events import events, active, cues. Tạo track = events(plan["timeline"]). Mỗi frame(t, poses) lấy từng e, age từ active(track,t,0.6) cho hiệu ứng kéo dài 0,6 giây. Lấy vị trí tiếp xúc tại e["at"] và giữ trên bề mặt. Dùng cues(track) để đặt tiếng theo (giây, id, tên) khi phối. Chỉ dùng âm thanh được phép. Tạo lại cả hình và lịch tiếng sau khi đổi nhịp. Loại đuôi hiệu ứng qua điểm cắt nếu đổi không gian.

## Xem thử và kiểm
Chạy scripts/render.py P out.mp4 --seconds 5 --stage motion rồi art rồi final (đổi tên đầu ra, thời lượng và --fps theo phim). Motion giới hạn chiều cao 480, art 720, cả hai 24 fps. Final giữ kích thước gốc. Luôn dùng t tính bằng giây, cùng seed, cùng quỹ đạo và thời lượng. Để giảm công dựng, scene đọc VIDEOART_PREVIEW_HEIGHT và vẽ theo tỉ lệ ngay từ đầu. Scene cũ chỉ được thu nhỏ khi mã hoá. --audio nhận bản phối đã chuẩn bị.

Tầng 12 xem bản mã hoá ở tốc độ thật, cả sau giây 2. Đánh dấu hình từ frame tiếp xúc, tiếng từ dạng sóng hoặc nghe từng đoạn. Không sao chép mốc dự kiến. Lưu Observed.json, ví dụ cấu trúc:
```json
{"fps":24,"events":{"step1":{"picture":1.25,"sound":1.26},"raise":{"picture":3.5}}}
```
Chạy python S/scripts/sync_qc.py P. Sửa nếu thiếu mốc hoặc lệch quá một khung sau khi tính độ trễ chủ ý. Nếu không tách được tiếng trong bản phối thì ghi chưa xác minh. Script đối chiếu số đo, không tự nhận diện tiếng. Nghe riêng phần nền, điểm chuyển và đoạn im lặng. Kiểm tra bàn chân, cánh tay và vải ở tốc độ thật.
