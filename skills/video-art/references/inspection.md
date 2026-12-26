# Đối chiếu từng vật thể

Sau tầng 8, lập Shots.json với khóa shots, mỗi dòng gồm id dạng chuỗi, title, image tương đối, start, end tuyệt đối, grid gồm 9 quan sát. Khi có MotionPlan.json thay thế, dùng timeline.shots cùng cấu trúc và actors. Ghi đúng tư thế gốc, hướng máy, hướng chân và thay đổi cần bù nếu khác ảnh.

Chạy `python S/scripts/inspection.py P` rồi chạy lại với `--check` sau mỗi lần đổi hồ sơ. Dùng ảnh thực trong thư mục P. Mở file offline, thử mọi cảnh, lưới, bộ lọc rỗng, vùng giao và mã nhỏ. Nếu sai mã hoặc hộp thì sửa hồ sơ trước. Gửi liên kết ở bước duyệt cùng giới hạn. Gói kèm ảnh theo đường dẫn tương đối. Không dùng bảng để chứng minh chuyển động đã tự nhiên.

Có thể thêm route vào actor, gồm các cặp [x,y] trong khoảng 0–1 theo thứ tự thời gian. Dùng mũi tên để phân biệt hướng chuyển động đề xuất và tư thế gốc. Nêu rõ trong source_review nếu thiếu lớp tạo hình. Mở thẳng cảnh bằng Doi-chieu.html#03 với mã cảnh tương ứng.

## So lại hồ sơ trên phim

Với phim có người, sau bản ghép đầu đủ thời lượng và mỗi lần đổi góc hoặc nguồn, chạy `python S/scripts/cast_sheet.py P P/motion.mp4 P/doi-chieu-v01.pdf`. Chọn tệp mới và chỉ đúng bản vừa dựng. Thêm `--font duong-dan.ttf` để dùng nhãn tiếng Việt. Phim phải bắt đầu cùng mốc với kế hoạch và giữ nguyên thứ tự, thời lượng các cảnh. Mỗi hàng ứng với một ID, cắt rộng quanh hộp cố định trong hồ sơ ở 10%, 50% và 90% thời gian vai đó. So cả dòng toàn cảnh.

Nếu vai ra khỏi hộp, thay vai, bị che hay biến mất, xác định do đường đi đã định hay do đổi bố cục. Sửa ảnh, danh sách vai, hộp, đường đi và thời điểm thử trong hồ sơ làm việc trước khi chạy lại kiểm tra. Tránh gán chuyển động của người đi ngang cho nhân vật trong hộp. Bảng này không tự theo dõi người. Xem toàn chu kỳ ở tốc độ thật để xét nhịp và chân trụ.

Với [Google Flow](google-flow.md), đối chiếu tên đợt, số ô và trạng thái của từng vai trên trang trước và sau khi gắn nguồn. Khi đổi ô hoặc đổi nguồn, tạo lại trang và xem lại cảnh ở tốc độ thật.
