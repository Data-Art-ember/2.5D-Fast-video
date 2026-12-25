# Dựng nhanh và giữ đúng chuyển động

Áp dụng ở tầng 10–12 của Prompt.md. Giữ nguyên ý đồ nghệ thuật, âm thanh, cấu trúc module, hồ sơ và vòng kiểm tra. Tham khảo [NVlabs Nano-code2video](https://github.com/NVlabs/nanolize/tree/b184db3dbd47c0a0b7ee6bf2fb9164c314239319/nano-skill/nano-code2video) về tính trước dữ liệu cố định, dùng chung hàm, kết xuất trực tiếp và kiểm tra khung đại diện. Không cần cài Nanolize.

## Lập kế hoạch trước khi dựng

1. Xác định chi tiết người xem phải thấy, phần đã duyệt và sai lệch không được phép. Lưu mốc thời gian, nguồn sáng, gió, máy quay, âm thanh trong một bảng dùng chung. Chỉ đọc tài liệu của kỹ thuật liên quan.
2. Chọn đoạn khó gồm lúc bắt đầu, cực đại, hồi phục, mép ảnh và điểm đổi cảnh. Dựng thử ở độ phân giải đích. Đo riêng bước tốn thời gian, kể cả lúc khởi tạo và nén nếu cần báo thời gian toàn quy trình.
3. Dùng hàm chung cho phép tính trùng. Tạo mặt nạ, lưới tọa độ, tham số ngẫu nhiên cố định và màu nền một lần mỗi tiến trình. Giữ nguyên thứ tự lấy số ngẫu nhiên. Tính gió một lần cho nhóm có cùng vị trí và thời điểm. Giữ độ trễ riêng từng vật. Không lưu mọi khung trong RAM. Bỏ qua vật hoàn toàn ngoài khung sau khi tính cả bóng, phản chiếu và độ nhòe.

## Chọn vùng tính cho từng hiệu ứng

Với vùng cố định hoặc quỹ đạo biết trước, dùng mặt nạ bao toàn bộ chuyển động. Cắt theo lưới đang tính. Đổi độ dịch và khoảng đệm về cùng đơn vị với mặt nạ. Thí dụ khi bản đồ chuyển động nhỏ hơn ảnh 4 lần, cần làm tròn độ dịch lên trên lưới nhỏ rồi cộng bán kính bộ lọc.

```python
from videoart.region import active_region
# union_mask includes every pose. Coordinates are in full frame pixels.
box = active_region(union_mask, padding=filter_radius + travel_px, align=4)
if box is not None:
    rows, cols = box
    # Preserve absolute coordinates and read from the original source.
    patch = effect(source, t, rows, cols)
    output[box] = patch
```

Trong ví dụ, source và output là hai ảnh khác nhau, output ban đầu là bản sao của source. effect là hàm của dự án. Với phép lấy mẫu lại, đọc từ ảnh gốc để tránh tạo viền giả ở mép vùng. Giữ nguyên gốc tọa độ và tỉ lệ nội suy. Vùng chuyển động theo thời gian như khói dùng giới hạn của toàn bộ hạt còn sống ở từng khung, gồm phần mờ. Xem scripts/videoart/smoke.py. Không phóng lại một vùng nhỏ nếu việc đó đổi tỉ lệ hoặc làm tròn khác.

Mùa vàng có 11 tán gần nhau nên có thể gom. Ở Cầu Vàng các cụm lá trải khắp sườn đồi, nên thử vùng nhỏ cho phản sáng mặt nước và tính chung gió trên từng nhánh. Khi vùng phủ gần hết ảnh hoặc chi phí cắt lớn, ưu tiên cách đơn giản. So mức RAM tăng do giữ dữ liệu với thời gian giảm.

## Kết xuất và chất lượng

- scripts/render.py nhận ảnh Pillow RGB hoặc mảng NumPy uint8 (cao, rộng, 3) RGB. Đảo BGR của OpenCV đúng một lần. Chỉ đổi kiểu trả về khi các nơi gọi đều tương thích. Một tiến trình có thể ghi thẳng mảng liên tục sang FFmpeg. Nhiều tiến trình trao đổi bản sao byte. Hạ số tiến trình khi thiếu RAM.
- Nếu có thời gian dư, thử lấy nhiều mẫu chỉ cho vật chuyển động nhanh gần máy. Dùng shutter của swallows khi phù hợp. Tránh làm mờ hai lần. So tại kích thước phát, nhất là viền, bóng và lúc vật đổi hướng. Giữ một mẫu khi không thấy lợi ích. Không giảm mật độ, số khung, chất lượng hoặc thay đổi nhịp đã duyệt để đạt chỉ số tốc độ.
- So cùng khung, cùng hạt giống, cùng độ phân giải và số tiến trình. Đo sau khi làm nóng, đổi thứ tự qua nhiều lượt. Báo đúng phạm vi. Với thay đổi chỉ để tăng tốc, đối chiếu RGB trước nén bằng np.array_equal hoặc băm từng khung. Khi có lệch, tìm điểm khác đầu tiên, tăng đệm hoặc quay về cách cũ và thử lại. Dùng ảnh ghép để sàng lọc, sau đó kiểm tra liên tục ở tốc độ thật, vùng 1:1, âm thanh và MP4 cuối. Không coi kiểm tra ảnh tĩnh là đã xem phim.

## Huế B · xử lý theo vùng và theo mảng
Trong make(scene), tạo lưới, mặt nạ và điểm sáng cố định một lần. Dùng from videoart.exact import bands, Rain. Tạo wet=bands(water), light=bands(fog,glow,padding=radius) rồi cắt các lưới cùng hàng trước khi tính sin, ánh sáng, sương. Bỏ qua vùng rỗng. Mặt nạ phải phủ trọn quỹ đạo và biên lọc. Giữ toàn khung khi máy hoặc nguồn sáng di chuyển ngoài vùng đã biết. Giữ thứ tự phép toán và kiểu dữ liệu. Không bỏ khung.
Tạo rain=Rain(image.shape,xy,velocity,lengths) một lần với tọa độ pixel, vận tốc pixel/giây, độ dài pixel. Trong frame(t), duyệt for x,y,h in rain.visible(t,sky,.9) để vẽ đúng thứ tự. Đây là mưa rơi thẳng đều có quấn biên, kiểm tra đầu giọt. Va chạm mái, cánh hoa và sóng vẫn dùng lịch sự kiện riêng. So khung thô với bản chuẩn ở cùng thời điểm và seed trước khi công nhận bảo toàn ảnh.

For old scenes with only Prompt.md use --legacy to warn and continue. New films still require MotionPlan.json. Run preflight.py explicitly to enforce it. Rendering checks existing plans in a separate process and publishes the MP4 only after successful encoding. Use a filesystem supporting hard links for the destination.
