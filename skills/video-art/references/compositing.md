# Ghép theo vùng và kiểm tra bản đã nén

Dùng cho cả Auto và Director. Ví dụ, người đã cầm ly đúng nhịp nhưng còn viền sáng. Giữ cảnh núi, máy quay và nhịp diễn. Chỉnh mép người và bóng bàn chân. Nếu cần đổi cả bầu trời hoặc di chuyển máy, dựng lại cảnh trước khi tạo bản chuẩn mới.

## Agent chọn theo dữ liệu đang có

| Dữ liệu của từng cảnh | Bước được nhận diện | Cần kiểm |
|---|---|---|
| Vai dùng `driver=plate`, `motion_file` và `plate_layout=matte` hoặc `packed` | `layer_reuse` dùng lại lớp đã tách qua [bộ đọc clip](../scripts/videoart/footage.py) | Đúng vai, đúng quyền, đủ hành động và đúng điểm bám. Bố trí lớp bằng `scene.frame(t, poses)` như cũ. |
| Nền cũ có vùng từng bị che, đã căn thẳng hàng với cảnh mới | `background_recovery` lấy màu nền ở thời điểm khác | Chỉ bật khi có sẵn phần nền vẽ bù. Nếu máy dịch chuyển, căn trước hoặc bỏ `occlusion` và `aligned`. |
| Có phim chuẩn và mặt nạ phạm vi sửa | `protected_region` giữ nguyên bên ngoài trước nén | Vùng trắng chứa cả vị trí cũ, vị trí mới, bóng, phản chiếu và các hiệu ứng được phép đổi. Vùng đen giữ nguyên. |
| Có mặt nạ nhân vật trên khung xuất | `seam_detection` tìm viền sáng và tối | Kể cả phim mới chưa có bản chuẩn. Xem lại tay, tóc, vành ly và nếp áo ở tốc độ thật. |
| Đã khóa vùng theo phim chuẩn | `outside_psnr` đo chênh lệch màu ngoài vùng sửa | So với bản chỉ nén lại cùng đường xử lý nếu có. |

Cảnh mới chỉ dùng lớp đã tách vẫn chạy được khi chưa có phim chuẩn. `techniques.py` nhắc agent chuẩn bị mặt nạ đúng cỡ. Khi chỉ có mặt nạ nhân vật, dùng `alpha` riêng để dò viền. Khi chỉ cần giữ nền, dùng cặp `reference` và `edit`. Không tạo bản đối chứng giả để bật đủ năm bước.

## Chuẩn bị một cảnh

1. Xem cả đoạn ở 1×. Xác định cảnh và các mã vật thể. So nguồn đã tách trước khi dùng [Flow V10](flow-v10.md). Giữ các quy tắc về quyền, Director, Pencil, offline và code-only. Chế độ chỉ vẽ bằng mã không nhận lớp video hoặc vùng khóa sao từ phim chuẩn.
2. Xuất các đường hình sau khi áp dụng vị trí, tỉ lệ, vật che và camera. Mỗi tệp bắt đầu từ hình 0 của **riêng cảnh**, đủ cả cảnh, tốc độ hình cố định, đúng `size` và `fps` của phim. Đặt điểm cắt đúng ranh giới khung. Dùng tệp trong dự án. Mặt nạ nên là video xám FFV1 trong MKV. `edit` chỉ nhận 0 hoặc 255. `alpha` và `occlusion` nhận 0–255. Đừng dùng mặt nạ phông xanh còn ở cỡ nguồn.
3. Chốt phạm vi sửa độc lập trước khi so các phương án. `alpha` mô tả độ che của lớp mới. `edit` rộng hơn, bao gồm cả bóng và vùng bị lộ. `occlusion` đánh dấu vật che cũ cùng các vùng phải loại khi lấy mẫu. `control` là bản nén lại phim chuẩn không chỉnh, dùng cùng cách giải mã, chuyển màu, bộ nén và thiết lập như phim sửa.
4. Thêm phần sau vào `MotionPlan.json`. Đổi `01` thành mã cảnh trong `timeline.shots`. Bỏ các trường tùy chọn khi thiếu dữ liệu.

```json
{
  "composite": {
    "01": {
      "reference": "plates/01-before.mp4",
      "edit": "plates/01-edit.mkv",
      "alpha": "plates/01-new-alpha.mkv",
      "occlusion": "plates/01-old-alpha.mkv",
      "aligned": true,
      "control": "plates/01-control.mp4"
    }
  }
}
```

`scene.frame` vẫn dựng ở kích thước giao phim, cả lúc xem thử. Dùng nền sạch dưới lớp diễn. Bộ dựng tự khớp thời gian, xử lý phần lộ ra và khóa vùng trước khi thu nhỏ bản xem thử. Nếu muốn phục hồi nền trước khi đặt lớp trong một bộ dựng riêng, gọi [recover(clean, holes, neighbours)](../scripts/videoart/recovery.py) với ảnh RGB uint8, mảng đúng/sai chỉ vùng cần vá và từng cặp ảnh cùng mặt nạ vùng thấy được. Đừng phục hồi hai lần.

## Lập lịch và xem bằng chứng

Đo trên cùng đoạn khó như [quy trình chấm clip](planning-and-regression.md). Với cảnh có `composite`, mỗi phương án dùng hồ sơ `pilot` JSON cùng đoạn ở cỡ xuất, kể cả khi chỉ có một phương án. Clip phải thể hiện đúng lớp đã ghép. `window` tính bằng giây từ đầu phim và bắt đầu đúng khung hình.

Khai báo `allocation.disk_mb`. Ví dụ dưới là **một lựa chọn** trong `allocation.choices.01`, minh họa bằng số giả định. Điền chi phí phần dựng cơ sở riêng, kể cả đọc lại lớp và dữ liệu Physika. `composite_cost` chỉ chứa phần tăng thêm khi phục hồi, khóa và kiểm clip. Đo thời gian toàn cảnh theo mili giây, RAM tăng ở đỉnh và chỗ đĩa phát sinh theo MiB. Ví dụ bộ lập lịch tính 3.900 ms, 512 MiB RAM và 28 MiB đĩa.

```json
{
  "name": "reuse",
  "cast": {"P1": "isolated_take"},
  "effects": ["wind", "matsynth"],
  "quality_ok": true,
  "pilot": "qa/01-reuse.json",
  "time": 3000, "mb": 440, "disk_mb": 20, "credits": 0,
  "composite_cost": {"time": 900, "mb": 72, "disk_mb": 8}
}
```

Giữ đủ vai và hiệu ứng thật trong `cast`, `effects`, `physics`. Không thêm năm bước ghép vào danh sách hiệu ứng. Bật tắt thử từng lớp gió, vật liệu, khói hoặc lửa trên hình sau khi đã khóa vùng. Nếu vùng khóa che mất chuyển động đã hứa, sửa phạm vi hoặc ý đồ trước khi duyệt.

Khi đã có mức chấp nhận từ phim mẫu, có thể thêm `limits` trong cấu hình từng cảnh. `min_db` là mức PSNR tối thiểu khi giữ nền. `max_flag_pct` là tỷ lệ mẫu viền nghi ngờ tối đa khi có `alpha`. Mặc định chỉ báo số đo. Không dùng một ngưỡng chung cho mọi phong cách.

Với `S` là thư mục skill và `P` là thư mục phim, thực hiện từ môi trường dựng. Hoàn tất kiểm kê, `Techniques.json` và hồ sơ thử trước khi lập lịch. Khi đổi đầu vào, chạy lại lệnh lập lịch rồi tạo lại trang đối chiếu.

```sh
python S/scripts/work_plan.py P
python S/scripts/inspection.py P
python S/scripts/techniques.py P
```

Mở `WorkPlan.json` → `queue` → cảnh cần xem. `composite.steps` ghi thứ tự, `reused` ghi mã lớp, `rejected` ghi số đo các phương án trượt ngưỡng. `composite_qc` là kết quả đoạn thử đã chọn. Agent xử lý đầu vào, đo và loại phương án không đạt. OR-Tools xếp **gói việc theo cảnh** vào nhóm phù hợp, kể cả các cảnh có chung một phần nguồn diễn. Ưu tiên chân thực và mượt trước chi phí. Khi không có bộ giải, lịch dự phòng ghi `HEURISTIC`. Không tự gửi dữ liệu lên mạng.

## Đọc kết quả cuối

`render.py` tự đo MP4 cuối trước khi công bố tệp. Mở `final.render.json` → `composite.shots`. Khi giao, quy trình kiểm lại dấu nhận diện tệp và tính lại kết quả. Để kiểm riêng phim có sẵn, chỉ cần thông tin thời lượng, cảnh, kích thước, tốc độ hình và `composite` trong kế hoạch.

```sh
python S/scripts/composite_check.py P P/final.mp4
```

| Kết quả | Cách đọc |
|---|---|
| `outside_pct`, `psnr_outside_db`, `psnr_control_db` | Diện tích được bảo vệ và độ gần màu trên toàn bộ điểm RGB đã giải mã ngoài vùng sửa. dB cao hơn nghĩa là sai khác nhỏ hơn. `infinite` nghĩa là trùng khít. Kết quả gần đối chứng cho thấy phần chênh có thể chủ yếu do nén. |
| `samples`, `flag_pct`, `reference_flag_pct` | Đo sáng tối ở 11 vị trí cắt ngang viền. Đánh dấu khi phần giữa vượt khoảng sáng tối hai đầu hơn 12 mức trên thang 255. Hai bản dùng cùng đường biên mới. Tóc, đường mực và ánh ngược cũng có thể bị đánh dấu. |
| `worst_edge_frame`, `worst_db_frame` | Mốc cần soi trong từng cảnh, đếm từ 0. Xem cả các hình lân cận và phát ở tốc độ thật. |

Khâu phục hồi tự động chỉ thử hai hình kề trong cùng cảnh. Nó loại vùng còn bị che, vùng có lớp mới dù chỉ hơi trong suốt và mẫu lệch quá 10 mức ở bất kỳ kênh màu nào so với nền đã chuẩn bị. Nếu không có mẫu phù hợp, nó giữ nền dự phòng. Camera đổi góc mạnh và phần bị che suốt cảnh vẫn cần nền vẽ bù. Phép đo viền giúp tìm chỗ cần sửa, không tự làm mờ đường nét. Luôn xem cả đoạn cùng [kiểm chuyển động](motion-control.md).
