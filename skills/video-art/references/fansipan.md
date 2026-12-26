# Giữ cảnh và thay chuyển động nhân vật

Trên cầu đá ở Fansipan, người đi còn đủ rõ để thấy dáng bị kéo. Tà áo che gót khiến việc ước lượng chân khó kiểm chứng. Bản V3 dùng 96 khung liên tục của lớp người đã tách, cùng đường máy và cảnh đã duyệt. Đầu trụ che tà áo khi đi qua. Độ bám chân ở phần bị khuất vẫn chưa thể đo trực tiếp.

## Quyết định tại kích thước xuất

1. Kiểm kê và dựng trang HTML theo [hướng dẫn đối chiếu](inspection.md). Ghi riêng từng người, vật cố định, vật che trước và vùng hiệu ứng. Dùng ảnh gốc làm mốc. Nếu hình nguồn thay đổi góc máy, đánh dấu cả tư thế đầu và cuối.
2. Đọc [phương án B](composite-b.md) và chạy `flow_grid.py route`. Xem đủ một bước ở 1×, kể cả trong toàn cảnh. Người nhỏ không đọc được cử chỉ dùng mã hoặc GNM. Nếu thấy rõ bước chân, tay hay tà áo và chuyển động ước lượng không đạt, dùng đoạn diễn được phép đã có hoặc tạo phần còn thiếu theo yêu cầu. Với hai người nắm tay, giữ cùng đồng hồ và chuyển đổi hình học. Gán mỗi điểm chồng cho một bên rồi hợp hai lớp trước khi lấy mẫu lại.
3. Giữ nền xa theo lớp. Dựng mặt đỡ, trụ hoặc lan can bằng hình học gần khi góc nhìn yêu cầu. Khóa đường máy và vị trí đổ bóng. Trừ chuyển động máy nguồn, đặt người lên mặt đỡ, chỉ áp máy đích một lần. Đo độ lệch theo nền cứng. Giữ nhịp nhô của đầu và biên độ tay. Nếu chân đang bước, giữ chuyển động thật tương đối với đất.
4. Xem đầu, giữa, cuối và mọi chỗ giao nhau. So cả vùng không sửa với cảnh đã duyệt trước khi nén. Khi người đi sau trụ, mặt nạ vật trước che cả màu lẫn độ phủ. Không làm mềm cạnh kiến trúc để che đường cắt.

## Ổn định viền

Với macOS 14 trở lên và công cụ Swift, có thể chạy `swiftc -O scripts/foreground.swift -o /tmp/foreground` rồi `/tmp/foreground clip.mp4 > masks.pgm`. Đọc từng ảnh P5 trong luồng, đổi về kích thước vùng cắt. Vision có thể chọn cả đồ vật nổi bật. Mặt nạ 1 × 1 rỗng báo thiếu chủ thể. Xem diện tích và vùng bao mỗi hình, thử khung cắt hẹp quanh người nếu áo hòa vào nền. Không để phần chân, chóp tóc hoặc cốc vượt khỏi vùng cắt. Trên nền tảng khác, dùng mặt nạ 8 bit có cùng kích thước ảnh.

```python
from videoart import steady_matte, clean_plate
from videoart.casting import unpack

# Dùng cùng vùng cắt và thứ tự kênh RGB. Ở biên cảnh truyền neighbors=().
neighbors = [(prev_rgb, prev_mask), (next_rgb, next_mask)]
a = steady_matte(rgb, mask, neighbors)
packed = clean_plate(rgb, a, occluder=front_mask)
rgba = unpack(packed)
```

`steady_matte` căn hai mặt nạ lân cận theo chuyển động rồi lấy trung vị có trọng số. Đặt strength bằng 0 để đối chiếu. Với vùng đổi tư thế hoặc che khuất đột ngột, kiểm tra lại trên từng hình. `clean_plate` dùng màu từ trong đường bao để giảm quầng. Mặt nạ vật che nhận 0–255 trong tọa độ ảnh đầu vào. 255 che kín. Tóc mảnh thiếu màu bên trong cần kiểm tra riêng. Không nhân màu với alpha thêm lần nữa. Lưu lớp đã đóng gói bằng mã hóa không mất dữ liệu.

## Kiểm tra trước khi giao

Kiểm nền sáng và tối ở tay áo, tóc, cốc và khoảng hở giữa hai người. Giữ mặt đất và kiến trúc ngoài mặt nạ gió. Tách phần [chống lặp vân](matsynth.md) khỏi vận tốc thác. So chuyển động với máy đứng yên rồi mở máy. Ghi rõ phần bị che, phần ước tính và nguồn thực tế của từng vai.

Với phim du lịch cùng phong cách, dùng tên địa danh địa phương ở góc trái và dòng tiếng Anh nhỏ hơn khi cần. Giữ cùng bố cục tựa đầu và cuối. Kiểm dấu, tên kho mã và nhạc đã nén. Số giây và phông chữ của mỗi dự án là lựa chọn dựng phim.
