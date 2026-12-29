# Đối chiếu chuyển động cho Auto và Director

Mục tiêu là chỉ ra **vật nào có dấu hiệu sai, ở giây nào và cần nhìn gì**. Agent chuẩn bị vùng đo, khoảng thời gian và tiêu chí từ kịch bản. Người làm phim không cần biết tên thư viện.

## Từ kiểm kê đến bản dựng

Xem ảnh và lớp nguồn ở đúng cỡ xuất --> chọn kỹ thuật từng vùng --> lập phép thử --> chọn phương án đủ chất lượng trong ngân sách --> kiểm đoạn khó --> kiểm cả phim ở tốc độ thật.

Auto tự làm các bước trên và lưu bằng chứng. Director dừng ở tranh và phương án, rồi dừng ở bản chuyển động. Chỉ ghi duyệt khi người dùng đã trả lời. Cả hai giữ nguyên đánh giá độc lập của [Workflow 3](workflow3.md). Nếu đổi nguồn, đường máy, giới hạn đo hoặc phương án đã duyệt, dựng lại trang đối chiếu và xin duyệt lại phần bị ảnh hưởng.

Dùng `S` cho thư mục skill, `P` cho dự án mới. Khi dựng lại phim cũ, làm trên bản sao. Phim nhiều cảnh hoặc dài từ 15 giây phải có `MotionChecks.json`. Cảnh ngắn có thể bật cùng quy trình bằng `--checks`.

```sh
python S/scripts/techniques.py P --init
# Sau khi hoàn thiện hai bảng, tạo lịch nếu cần, rồi cập nhật trang đối chiếu.
python S/scripts/techniques.py P
python S/scripts/inspection.py P
python S/scripts/preflight.py P --stage motion
```

Nếu đã có `Techniques.json`, hoàn thiện bảng đó và chạy `python S/scripts/techniques.py P --checks` để tạo phần kiểm chuyển động còn thiếu. Các lệnh tạo nháp không thay thế quyết định cũ. Khi tiếp tục, chạy `techniques.py P` và kiểm tra yêu cầu còn thiếu. Lệnh báo cần tạo lại trang đối chiếu nếu vừa đổi kế hoạch.

## Nhìn theo từng vùng

Giữ ID, loại gốc và tọa độ trong Inventory.md. Một vùng có thể có nhiều vai trò. Ví dụ trong MotionPlan.json có thể thêm `"object_traits":{"E4":["steam","edge"],"WB3":["reeds","fixed"],"E1":["walk"]}`. Danh sách này cộng vào loại gốc và các gợi ý từ mô tả. Khi gợi ý sai, dùng `"exclude_traits":{"B1":{"cloud":"Mây là hoa văn in trên lá cờ"}}`. Chỉ bỏ nhãn suy ra, giữ loại gốc và các nhãn khai tay. Nếu bật cùng kỹ thuật cho một số mã và bỏ mã khác, nêu lý do trong hàng của cảnh ở Techniques.json, ví dụ `"omitted":{"matsynth":{"B2":"Vân gỗ quá xa để nhìn rõ ở cỡ xuất"}}`. Nếu bỏ toàn bộ một kỹ thuật thì vẫn ghi lý do ngay trong trường của kỹ thuật đó. Mỗi lý do cần đủ cụ thể, tối thiểu 12 ký tự. Với hồ sơ cũ, từ gợi ý Việt và Anh chỉ giúp tìm ứng viên. Xem lại ảnh, kể cả chi tiết chưa có gợi ý. Dùng `other` nếu quan sát cho thấy loại gốc đã đủ. Chọn lại trong Techniques.json, ghi lý do khi bỏ qua và đối chiếu rủi ro sau khi thay đổi.

| Hình ảnh | Quyết định | Vùng đối chứng |
|---|---|---|
| Đất, gỗ, đá, tường | Thử Matsynth nếu ánh sáng hoặc góc nhìn làm lộ bề mặt | Chọn đoạn thẳng, tránh người, bóng, chữ và phản chiếu |
| Mây tràn đèo | Dùng gió và tốc độ theo độ sâu. Thử Synth-6K B5 nếu lộ ô vân | Đo vệt mây riêng, loại chuyển động do máy |
| Đồi lau | Cho ngọn uốn theo gió, lệch nhịp và giữ gốc | Tách lối đất, gốc và ngọn |
| Ly nóng | Tách từng miệng ly, bám tay và giữ hai luồng hơi riêng | Đo độ kín của lớp tách và độ tràn phía trên. Xem hơi ở tốc độ thật |
| Người | Dùng quy tắc [phương án B](composite-b.md). Kiểm nguồn đã có trước. Với vai xa, thử mã hoặc đo MoCap và khớp GNM khi cần | Tách thân, chân trụ, ống tay và phần bị che. Không suy ra chân trụ từ nhịp áo |

## Lập phép thử trước khi sửa

Agent điền nháp `MotionChecks.json` trước khi dựng. Mỗi mục có `id`, `shot`, `role` từ nháp, `window` theo giây tuyệt đối trong một cảnh, `box` theo trái, trên, phải, dưới từ 0 đến 1. Chọn lát cắt tối đa 4 giây, đủ ít nhất bốn mẫu hợp lệ và nên dài từ 1 đến 2 giây. Có thể thêm nhiều vùng cho một vai trò, ví dụ hai ly. Không để toàn cảnh thay cho viền tay.

Đặt ngưỡng từ chuyển động dự kiến hoặc đoạn tham chiếu sạch cùng góc máy, độ phân giải và tốc độ phát. Cố định trước khi so phương án. Không nâng ngưỡng để làm mất cảnh báo. Mẫu dưới đây chỉ minh họa vùng mây đã ổn định máy.

```json
{"version":1,"checks":[
  {"id":"M1","shot":"01","role":"clouds","test":"drift",
   "box":[0.35,0.22,0.58,0.35],"window":[0.4,1.9],
   "direction":[1,0],"degrees":35,"limits":[0.3,8]}
],"manual":{}}
```

| Phép đo | Cách dùng |
|---|---|
| `drift` | Hướng dương sang phải và xuống dưới. Với từng cặp cách khoảng 0,25 giây, đo hướng trung bình và tốc độ ở phân vị 90 trong vùng. Xét trung vị tốc độ ấy và cảnh báo cả đỉnh ở phân vị 90 theo thời gian. Ít nhất 70% cặp cần đúng hướng. Tốc độ tính bằng pixel mỗi giây quy về chiều cao 1080. |
| `rigid` và `flex` | Bám điểm ảnh và loại chuyển động chung của mặt phẳng. Đo phần còn lệch ở phân vị 90 theo điểm. Với vùng cứng kiểm phân vị 90 theo thời gian, với vùng mềm kiểm trung vị. Cùng đơn vị với drift. |
| `appearance` | Bám phần giữa thân sau khi bù dịch chuyển. Điểm bằng một trừ độ tương quan, từ 0 đến 2. Gần 0 lâu có thể là kéo cả mảng. Dáng khác nhau do đổi sáng cũng có thể làm điểm tăng. Luôn xem thêm chân và vật che. |
| `coverage` | `luma` từ 1 đến 254. Đo tỉ lệ điểm sáng bằng hoặc trên mức đó. So phân vị 5 và 95 với khoảng 0–1. Dùng trên mảng có tương phản, tránh suy đoán vật thể qua màu. |
| `reference` | `reference` là đường dẫn clip chuẩn khác trong dự án. `offset` cộng vào giây phim để tìm giây chuẩn. Cùng bố cục và tỉ lệ khung. Đo sai khác độ sáng tuyệt đối ở phân vị 98 theo vùng rồi phân vị 90 theo thời gian, thang 0–255. Kiểm tra lệch căn và ánh sáng trước khi kết luận mất chi tiết. |

Nếu máy chuyển động, dùng `anchor` là hộp trên vật cứng cùng độ sâu để trừ dịch chuyển máy cho drift. Với máy tiến lùi, dùng `end_box` cho thay đổi tuyến tính hoặc `track` gồm các cặp [giây, hộp] tăng dần bao trọn khoảng đo. Lấy hộp theo đường máy và độ sâu của vật neo, tránh đi theo chính vệt mây. Chỉ dùng một cách bù. Chuyển động đo được là ước lượng hình ảnh.

Khi không thể đo một chi tiết bị che, dùng `manual` với khóa `ID/role` và lý do cụ thể, giữ ít nhất một phép đo được ở cảnh liên quan. Từng phiếu duyệt motion, art, final phải có nhận xét `manual` cho đúng các khóa đó. Không kết luận về phần bị khuất.

## Xem và sửa

`render.py` ghi `motion.proof.json` và `motion.proof.html`, tương tự cho art và final. Từ Doi-chieu.html mở trang của bản đã dựng. Xem các khung liên tiếp, hướng dự kiến, hướng đo và bấm mốc giây để xem phim. Báo cáo gắn với kế hoạch và tệp phim. Khi báo lỗi, giữ bản thử, sửa tại nguồn rồi xuất đường dẫn mới. Thiếu bằng chứng, sai mã, sai thời điểm, vượt ngưỡng hoặc báo cáo cũ đều chặn bước kế tiếp. Xem lại toàn cảnh và hai phía mỗi điểm cắt ở 1×, nhất là ánh sáng, gió, vị trí và vật che. Kiểm tra tự động chỉ bao phủ các vùng và thời điểm đã khai báo.

Xem lại độc lập bằng `python S/scripts/motion_proof.py P FILM.mp4 NEW.html`. Lệnh này không cấp duyệt. Giữ một biến thay đổi mỗi lần. So với bản đang dùng, cùng ảnh, đường máy, mốc thời gian và cách đo. Nếu phần còn lại đã tốt thì dừng thử sau phương án đầu đáp ứng mục tiêu.

Đọc [chọn lịch và kiểm thử lại](planning-and-regression.md) cho các dự án có nhiều phương án hoặc khi nâng cấp skill. Cách xem chuỗi hình và so chuyển động lấy ý tưởng từ [Motion Review](https://github.com/NVlabs/nanolize/blob/940679f08ea7666a84a7cdf4b09557a5a0502dd7/nano-code2video/harness/docs/TIME.md) và [Motion Proof](https://github.com/NVlabs/nanolize/blob/940679f08ea7666a84a7cdf4b09557a5a0502dd7/nano-code2video/harness/docs/PROOF.md) của NVIDIA. Phần đo tại đây dùng OpenCV và giữ hướng trôi tổng thể.
