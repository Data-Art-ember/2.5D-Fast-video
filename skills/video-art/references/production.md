# Dùng thư viện và nghiệm thu

Làm việc trong thư mục phiên bản riêng. Giữ thông số riêng ở dự án. Không đọc mã lạ rồi chạy khi chưa kiểm tra. Thư viện là các khối để agent ghép theo cảnh, không có bộ nhận diện tự động mọi vật từ ảnh.

## Thư viện dùng chung

Xem [mười một mô-đun từ Sơn Đoòng, Mùa vàng và Hồ Gươm](library.md). Đọc assets/demo/scene.py để ghép máy, ánh sáng, cửa mở và đàn én, assets/lake/scene.py để ghép cành, lá, mặt nước và ghe.

- `scripts/layers.py` nhận ảnh và danh sách lớp theo thứ tự xa đến gần. Mỗi lớp gồm mặt nạ xám và hàm vẽ. Trắng cho phép thay đổi, đen bảo vệ, xám hòa biên. Đưa lớp che phía trước lên cuối. Vẽ lại phần bị che trong ảnh gốc nếu có vật rời đi.
- `scripts/airflow.py` dùng khi có gió. Wind nhận mốc đỉnh tính bằng giây, thời gian lan qua khung, hướng ±1, vị trí tâm theo tỷ lệ 0–1. Tùy cảnh đặt lại các giá trị. Dùng pulse để điều khiển lực ở điểm bám, nhân với hướng nếu cần lệch ngang. Dùng shift cho vật bay từ điểm phát cố định. Không nhân vận tốc tức thời với thời gian vì vật có thể giật lùi. Dùng tham số riêng cho từng chất liệu.
- `scripts/render.py` lấy mẫu hàm frame(t, poses) của Workflow 3 trong scene.py do agent chuẩn bị. Trả ảnh Pillow RGB hoặc mảng NumPy RGB uint8 (cao, rộng, 3) kích thước chẵn, t tính bằng giây. Tính trạng thái theo mốc tuyệt đối, giữ hạt ngẫu nhiên cố định hoặc lưu trạng thái vật lý theo bước thời gian. Với cảnh cần công cụ 3D khác, chỉ dùng phần kiểm tra nếu phù hợp.
- `scripts/check.py` dùng ffprobe và FFmpeg để đếm hình, kiểm tra thời lượng, âm thanh và lỗi giải mã. Không đánh giá được chất lượng mỹ thuật, độ trượt chân hay nhạc có hợp cảnh.

## Chạy

Đặt S là đường dẫn tuyệt đối tới thư mục chứa SKILL.md và P là đường dẫn tuyệt đối của phiên bản dự án. Dùng môi trường Python có Pillow, FFmpeg và ffprobe trong PATH. Đặt các tệp do agent viết trong P. Thư mục scripts nằm trong đường dẫn import khi chạy render.py. Sao chép mô-đun cần dùng vào dự án khi đóng gói. Chuẩn bị nhạc dài đúng thời lượng, không tự cắt hoặc đệm im lặng cho đủ.

```sh
uv run --with numpy --with opencv-python-headless --with pillow --with scipy python "$S/scripts/render.py" "$P" "$P/film.mp4" --audio "$P/audio.wav" --seconds 15 --fps 60
uv run --with numpy --with opencv-python-headless --with pillow --with scipy python "$S/scripts/check.py" "$P/film.mp4" --seconds 15 --fps 60 --size 1920x1080
```

Thay thông số theo cảnh. Bỏ --audio và dùng --silent khi kiểm tra nếu chủ đích không có âm thanh. Nếu kết xuất lỗi, không bàn giao tệp dở dang. Tạo tên mới khi thử lại.

## Kiểm tra rồi tự sửa

Xem khung đầu, giữa, cuối, trước và sau điểm nhấn, một chu kỳ chuyển động và đoạn chuyển cảnh. Nghe qua điểm nối và đuôi nhạc. Khi người xem khó thấy, so bản cũ và mới cạnh nhau cùng thời điểm ở tốc độ thật, sau đó mới dùng cận cảnh hoặc quay chậm để tìm nguyên nhân. Kiểm tra hình ở kích thước xem thực tế.

Đối chiếu vùng đã khóa trên ảnh trước nén. Tách chuyển động nền khỏi cú nhấn. Kiểm tra chân trụ, tay chân đối nhịp, ánh sáng, viền tóc, thứ tự che, phản chiếu, giao nhau, biên ảnh. Kiểm tra chi tiết từng được yêu thích còn hiện diện. Khi nối dài, tiếp tục mô phỏng, bổ sung dữ liệu ở mép, lập câu kết âm thanh và kiểm tra qua mốc thời lượng cũ. Không lặp hoặc kéo chậm đoạn cũ cho đủ. Dừng khi đáp ứng brief và không còn lỗi quan sát được trong các phép thử, ghi rõ phần chưa kiểm chứng.

<a id="tu-kiem"></a>
## Tự kiểm trước bàn giao

**Trước khi xuất cả phim.** Chọn mốc có nguy cơ cao nhất theo cảnh. Ví dụ khi chủ thể gần máy nhất, vật che đi qua khung, ánh sáng đổi nhanh hoặc cánh đổi chiều. Ghi mốc, vùng cần xem và dấu hiệu đạt vào hồ sơ cảnh. Dựng thử đoạn ngắn có cả phần dẫn vào và thoát ra, đúng độ phân giải, tốc độ và kiểu nén đích. Dùng bảng ảnh nhỏ để tìm mốc, sau đó xem vùng rủi ro ở tỷ lệ 1 pixel phim ứng với 1 pixel hiển thị.

**Trong mỗi lần thử.** Xem tốc độ thật để đánh giá nhịp --> xem khung liền kề để tìm nguyên nhân --> điều chỉnh đúng lớp --> xem lại cùng mốc và hai phía. Giữ nguyên thời gian tuyệt đối và hạt ngẫu nhiên để so sánh. Khi sửa một lỗi, kiểm tra tác dụng phụ. Ví dụ làm mịn có thể mất vân, thêm vân có thể tạo đối xứng, làm nhòe chuyển động có thể tạo nhiều đường viền. Dừng khi lỗi đã hết trong phép thử hoặc chạm giới hạn nguồn có thể giải thích. Không tự thay đổi ý đồ đã duyệt.

**Sau khi xuất.** Kiểm tra trực tiếp MP4 cuối cùng. Nghe âm thanh qua điểm nối, kiểm tra lại các vùng đã sửa và các chi tiết phải giữ. Nếu chỉ hỏng một đoạn, ưu tiên dựng lại đoạn đó khi có thể giữ trạng thái mô phỏng, thông số mã hóa, mốc khung độc lập và đồng bộ tiếng. Kiểm tra không thiếu hoặc trùng hình tại mối nối. Nếu không bảo đảm được, xuất lại toàn bộ. Cập nhật clip so sánh và gói nguồn theo bản cuối.

**Ghi nhận.** Trong hồ sơ cảnh ghi mốc --> lỗi --> thay đổi --> kết quả kiểm lại. Nêu rõ đã xem đoạn nào, đã nghe gì và phần nào chỉ kiểm bằng công cụ. Đếm đủ khung và giải mã thành công chỉ xác nhận kỹ thuật. Nếu chưa phát được ở tốc độ thật, ghi rõ giới hạn và dùng chuỗi khung liên tiếp để kiểm phần có thể xác minh.

## Kiểm trước khi xuất
Theo [Huế V8](hue.md), agent ghi MotionPlan.json và chạy `python "$S/scripts/preflight.py" "$P"` trước bản đầy đủ. Không xóa Prompt.md để tránh kiểm tra. Chỉ dùng --legacy với dự án trước Workflow 3. Ở Workflow 3 làm đủ [các bước trước xuất](workflow3.md), gồm cả kiểm trang đối chiếu.
