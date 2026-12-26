# Nền dựng bằng code, người ghép riêng

Dùng phương án B làm mặc định cho phim mới. Chế độ này chỉ chọn cách dựng. Quyền gửi ảnh, tạo clip và chi phí vẫn theo yêu cầu của người dùng. Tên B ở đây độc lập với nhánh nhận ảnh hay tạo ảnh trong Workflow 3.

## Quyết định cho từng vai

Đọc ảnh ở đúng kích thước xuất, nhìn cả lúc bị che. Cần thấy được hành động chính và các điểm tiếp xúc. Đánh dấu từng vai bằng hai giá trị boolean `clear` và `moving`. Không xác định được thì dùng nguồn cục bộ trước. Không suy ra mức rõ chỉ từ số điểm ảnh.

| Quan sát | Chọn nguồn |
| --- | --- |
| Người thấy rõ, có diễn xuất cần thấy | Dùng người đã tách từ clip được phép nếu khớp dáng, hướng và ánh sáng. Khi thiếu, chỉ cân nhắc Flow nếu được phép. |
| Người nhỏ, xa hoặc bị che nhiều | Dùng GNM có sẵn, `visitor` cho đi bộ phù hợp hoặc chuyển động lập trình có điểm bám. Không xếp ô Flow. |
| Người đứng yên, tượng, phong cảnh | Giữ trong ảnh hoặc dựng bằng code. Ghi lý do, ví dụ `kind: still_person` trong Inventory. Chỉ dùng tag human cho vai chuyển động. |
| Động vật | Quỹ đạo riêng hoặc mẫu cục bộ. |
| Chỉ dùng code hoặc chỉ dùng ảnh gốc | Không lấy điểm ảnh video. Chỉ đo clip khi được phép. Không gọi web khi yêu cầu ngoại tuyến. |

Trong MotionPlan.json mới, đặt `"motion_policy":"B"`. Thử `python S/scripts/flow_grid.py route P` trước khi chuẩn bị lưới. Lệnh in gợi ý từng ID, không liên hệ dịch vụ. `isolated_take` là dùng lại cảnh khớp đã có. `flow_cutout` là ứng viên cần người diễn. `gnm_or_code` và `code` chạy cục bộ. Luôn ghi bằng chứng quan sát vào tầng 8, kể cả những người không vào lưới.

## Đưa người vào phim

1. Dựng nền sạch từ ảnh. Kiểm tra khi tắt người. Tái tạo bề mặt bị che và bỏ bóng cũ nếu bóng sẽ di chuyển. Tách trụ, cành, tay vịn ở trước nhân vật. Tránh kéo giãn ảnh dưới viền tóc.
2. Nếu cần tạo clip, làm theo [hướng dẫn tạo nhiều ô](google-flow.md). Chia ô chỉ tách các khung. Vẫn cần tạo mặt nạ người theo thời gian. Dùng nguồn được phép, đánh giá tay, tóc, gấu áo, chân, vật cầm ở các khung sát nhau và không mang cảnh nền của ô vào phim.
3. Với video ô, bỏ qua driver để dùng mặc định `plate` với `plate_layout: matte`. Khai `matte` trong hàng đã duyệt của cells/review.json bằng đường dẫn video mặt nạ tính từ gốc dự án. Mặt nạ trắng là người, đen là nền. Độ phân giải, số hình và tốc độ phải khớp clip ô. Lệnh bind ghim mã băm và đường dẫn. Mỗi người có thể có mặt nạ riêng.
4. Với clip cục bộ đã tách từ Flow, ghi `origin: flow`, `clear: true`, `moving: true`, `driver: plate`, `sources: []`, `plate_layout: packed` và `motion_file`. Lưu tệp không mất dữ liệu, nửa trái là RGB nhân độ phủ, nửa phải là cùng độ phủ ở cả ba kênh. Có thể dùng `videoart.casting.isolate(rgb, mask)` để đóng gói. Mỗi hình trong poses đi qua `videoart.casting.unpack` để lấy RGBA đã nhân độ phủ. Phép ghép là RGB đã nhân cộng nền nhân phần còn trong suốt. Đừng nhân độ phủ lần hai.
5. Bù máy nguồn rồi neo chân, đổ bóng từ chính dáng người và chiếu người cùng máy với cảnh. Nếu đổi tốc độ, màu và mặt nạ phải đi qua cùng trường chuyển động. Tránh dùng một chu kỳ cho cả đám đông. Chỉ chuyển qua MoCap --> GNM cho một ô Flow khi có yêu cầu đặc biệt, với `measure_only: true` và driver track hoặc hybrid. Tái dùng các track cục bộ không cần gọi Flow.
6. So ảnh sạch, người trên nền trơn và hình đã ghép ở 1×. Cảnh không có người phải chạy được mà không cần clip. Kiểm phần nhìn thấy khi máy tiến, bóng cũ, hướng bước, cổ tay, viền tóc và thứ tự che khuất. Ghi rõ nếu tư thế, chiều sâu hoặc mặt khuất được ước lượng. Kế hoạch cũ có driver rõ ràng vẫn có thể chạy với định dạng cũ.

## Không gian và vật liệu

Bắt đầu với bố cục lai. Giữ cảnh xa theo lớp 2,5D và dựng khối 3D ở trụ, sàn, vòm hoặc mái gần khi cần thay đổi góc nhìn, bóng hoặc che khuất. Giữ cảnh phẳng nếu không có chi tiết nào cần nổi khối. Khi cần camera đi trong không gian, dùng lưới địa hình, khối kiến trúc, máy phối cảnh và kiểm độ sâu trên toàn cảnh. Đọc [Matsynth và camera](matsynth.md). Không tuyên bố đã khôi phục được mặt sau hoặc người 3D đầy đủ từ một ảnh và một clip quay chính diện.

## Rà lại ba lỗi dễ thấy

| Dấu hiệu | Kiểm tra và sửa |
| --- | --- |
| Người đứng yên, nền dợn theo máy | Tắt người và hiệu ứng. Bám các giao điểm gạch, hàng trụ và cạnh nhà trên từng mặt phẳng. Nếu độ sâu ước lượng làm méo ảnh, giảm dịch máy hoặc chỉ xoay máy tại chỗ. Neo gót vào sàn rồi mới cho tà áo chuyển động. |
| Người đi như bị kéo | Xem riêng đường đi của hông và hai chân trên mặt đất khi tắt máy lia. Chân trụ phải bám cùng điểm trên đường cho tới lúc nhấc gót. Kiểm cả ở máy cuối. Khi khớp chân bị áo che, dùng bước dựng bằng code và ghi rõ phần ước lượng. |
| Thiếu ngón tay, có viền quanh vải | Đặt ảnh, clip nguồn, mặt nạ và bản ghép cạnh nhau. Kiểm nền sáng và tối. Khử màu nền cũ trước khi làm mềm mép. Tách độ trong của vải khỏi bàn tay. Giữ đúng phần bị che nếu nguồn không đủ. Nếu bù từ một tư thế khác, lưu khung cho mẫu và ghi rõ phần dựng thêm. |

Khi thấy một cụm mây hay bọt nước quay lại, xem [phép thử chống lặp](matsynth.md#chống-lặp-ở-thác-mây-và-nước).

[Bài học từ Fansipan V3](fansipan.md) · Thử lại ở kích thước xuất khi chuyển động nhỏ vẫn nhận ra được. Kiểm vùng khuất trước khi kết luận độ bám chân.
