# V10 · Một vai diễn trên phông trơn

Dùng khi người nổi bật diễn động tác phức tạp hoặc máy tiến gần và thiếu clip phù hợp. Kiểm tra cỡ người ở cuối cú máy. Giữ các vật người đó cầm trong cùng hình. Với nhóm vai độc lập nhỏ, xem [lưới nhiều ô](google-flow.md). Giữ quy định về quyền gửi ảnh, lượt tạo, Director, Pencil, offline và code-only. Bộ liên kết hiện chỉ nhận người.

Trước khi tạo lại, tìm đoạn diễn và lớp đã tách có thể dùng lại. Sau khi đặt lớp theo camera, xuất mặt nạ ở cỡ phim để [dò viền và giữ vùng ngoài](compositing.md). Chỉ mượn nền từ hình đã căn khớp trong cùng cảnh.

1. Tách người từ tranh thành PNG RGBA nền trong suốt, phục hồi chi tiết bị che nếu cần. Chuẩn bị nền sạch riêng, xóa người và bóng cũ, vá phần sau cây, đá và chữ. Giữ bản lớn tới cuối.
2. Trong mục flow của vai dùng mẫu dưới đây. Chọn driver plate và plate_layout matte. Tạo batch riêng. Chọn blue nếu áo có xanh lá. Khung ngang hữu ích khi dang tay. Lệnh prepare tự đặt người cao tối đa 64% và rộng tối đa 76%. Bản thử cao 80% từng chạm mép tay 48/192 hình.
3. Mở start.png và prompt.txt. Kiểm toàn bộ tầm tay, tóc, chân, vạt áo và đạo cụ. Khi có quyền, đưa ảnh đầu vào Flow, giữ máy đứng yên và cùng phông từ đầu đến cuối. Không tạo nguyên cảnh rồi đổi nền. Không ghép hai bản của một vai trong cùng lượt.
4. Tách clip, tạo mặt nạ và xem toàn bộ ở tốc độ thật. Đổi ngưỡng trong flow_solo.key nếu sắc nền khác. Xem riêng các hình chạm mép. Nếu mất chi tiết, nới khung và làm lại khi được phép. Ghi matte vào review.json rồi bind theo [quy trình chung](google-flow.md).
5. Dùng steady_matte khi viền rung, clean_plate để khử viền trên RGB gốc và nhân màu với độ phủ một lần trước khi đổi cỡ. Với hình đã nhân sẵn dùng unpack trực tiếp. Khớp sắc độ tranh, bóng sát chân, ánh hắt và sương. Neo chân cùng mặt đá. Lấy mẫu từ clip lớn ở mỗi hình. Tà áo trong clip chuyển động cùng người. Muốn điều khiển riêng cần tách và vá lớp.
6. Thử cú tiến chậm rồi tăng dần. Mẫu V10 có người và đá 3,8×, tùng 3,9×, núi 2,18×, mây xa/giữa/gần 2,28× / 2,82× / 4,4×. Hai dải sương gần trôi ngang, chữ mờ trong hai giây đầu. Đây là thông số tham khảo. Giảm zoom khi nền vỡ, chân trượt hoặc lộ lỗ. Không thể quay quanh người từ một góc. GNM không bắt buộc.

```json
{"flow":{"batch":"red","cell":1,"clear":true,"moving":true,"frame":"Frames/red.png","screen":"green","prompt":"The man turns slightly, raises his right arm and slowly lowers it. His robe flutters gently. His feet stay planted."}}
```

```sh
python S/scripts/flow_grid.py route P
python S/scripts/flow_grid.py prepare P red --size 1280 720 --seconds 8
# Sau khi có clip đúng kích thước và thời lượng
python S/scripts/flow_grid.py split P red P/take.mp4
python S/scripts/flow_key.py P/Flow/red/cells/01.mp4 P/masks/red.mkv green
```

## Kiểm tra phụ trên máy

Nếu đã cài [LibreYOLO26l-seg](https://huggingface.co/LibreYOLO/LibreYOLO26l-seg), có thể kiểm người ở cả khung rộng và khung gần. Trên máy này, tìm Python trong ~/.local/share/video-art/libreyolo/bin và tệp trọng số trong weights/LibreYOLO26l-seg.pt của cùng môi trường. Chỉ dùng khi có sẵn, không tự tải. Mở đường dẫn tuyệt đối tới trọng số bằng LibreYOLO rồi gọi trên ảnh RGB dạng PIL với classes=[0], imgsz=640, conf=0.25 và save=False. Kiểm số người, mặt nạ trống, vùng bị che và thay đổi diện tích đột ngột so với chuyển động máy. Xem lại ảnh thật trước khi sửa.

Khi phông trơn sạch, ưu tiên mặt nạ từ màu nền. Mặt nạ phân vùng là bằng chứng phụ. Một khung phát hiện đủ người vẫn có thể mất ngón tay hoặc vạt áo. Với mục tiêu đo khớp, xem [MediaPipe và GNM](measured-motion.md). Trọng số và thư viện tùy chọn nằm ngoài gói skill.
