# Lập lịch trước khi dựng và kiểm thử khi thay đổi quy trình

## Thứ tự ưu tiên

Mục tiêu là chuyển động tự nhiên, liên tục và đúng phong cách đã duyệt. Agent tìm đoạn khó nhất có đủ một hành động hoặc một nhịp chuyển động. So hai cách trên cùng khung, cửa sổ thời gian, bố cục, máy quay, kích thước và tốc độ xuất. Xem trọn đoạn ở 1× rồi xem từng khung quanh điểm tiếp xúc. Giữ phim thử ngắn trong dự án. Chỉ chấm sau khi xem.

| Điểm | Chân thực trong phong cách đã chọn | Độ mượt |
|---|---|---|
| 5 | Điểm neo, vật che, lực, quán tính, màu và bóng thuyết phục cả ở đoạn khó | Cử động liên tục, đổi hướng tự nhiên, mép ổn định cả khi xem chậm |
| 4 | Có chi tiết nhỏ lộ khi soi, bố cục và tiếp xúc đúng khi xem bình thường | Có dao động nhỏ khi soi, chuyển động không vấp ở 1× |
| 3 | Đạt mức tối thiểu sau khi xem, còn giới hạn nhỏ cần ghi rõ | Nhịp đọc được, chưa mượt bằng phương án khác |
| 1–2 | Sai điểm tựa, vật xuyên nhau, nguồn sáng hoặc lớp ghép vô lý | Giật, nháy, trượt chân, đứng hình ngoài ý đồ |

Lỗi thấy rõ, sai brief hoặc thiếu quyền dùng nguồn đều loại trước khi tính. Đặt quality_ok bằng false và ghi lý do. Nếu mọi cách đều lỗi thì sửa, dựng thử lại. Không gán điểm theo tên công cụ hoặc giá. Điểm là đánh giá có bằng chứng của người hoặc agent xem phim. OR-Tools không tự xem hay chấm phim.

Bộ giải [OR-Tools CP-SAT](https://github.com/google/or-tools) giữ giới hạn RAM, thời gian, lượt và ổ đĩa, sau đó tối ưu lần lượt theo thứ tự sau.

Điểm thấp nhất giữa hai tiêu chí trên các cảnh được chấm --> tổng các điểm yếu hơn của từng cảnh --> tổng điểm hai tiêu chí --> ít lượt tốn phí hơn --> thời gian của hàng đợi dài nhất ngắn hơn.

Ví dụ cùng nằm trong ngân sách, phương án 4/5 và 4/5 thắng phương án 5/5 và 3/5. Cách này bảo vệ cảnh yếu nhất trong phim. Nếu có nguồn khớp dùng lại, vẫn phải xét độ tự nhiên ở cỡ xuất. Giữ các điều kiện riêng của Pencil, code-only, offline, quyền Flow và phê duyệt Director.

## Chọn phương án và giao việc

Đọc [bảng kỹ thuật theo dấu hiệu](ta-xua.md) và [kiểm chuyển động](motion-control.md). Mỗi cảnh là một việc trong hàng đợi chuẩn bị. Mỗi phương án có thể phối hợp nhiều lớp khác nhau, kể cả nhiều nguồn vật lý trong một cảnh. Đo cả tổ hợp vì các lớp có thể tranh RAM hoặc che nhau. OR-Tools xếp việc theo cảnh, không tự chạy mô phỏng hay gọi dịch vụ. Agent thực hiện các việc con theo từng mã trong lựa chọn đã chốt.

Với cảnh đơn giản, dùng bộ chọn cũ. Khi chỉ biết số hình, chạy `python S/scripts/work_plan.py P --frames 2` để ước tính hai hàng đợi. Đây là số hình, chưa đo thời gian và chưa duyệt phương án. Các cảnh dùng chung một bộ clip diễn ở cùng hàng đợi.

Dùng allocation khi có lựa chọn cần so, khi chia tài nguyên, khi có lớp vật lý đang bật hoặc khi có `composite`. Với [ghép theo vùng](compositing.md), thêm `composite_cost` riêng trong từng phương án và luôn dùng hồ sơ clip thử JSON. Các bước ghép và kiểm sẽ đi cùng việc của cảnh. Cảnh có chung nguồn diễn được giữ trong cùng nhóm ngay cả khi có thêm vai khác. Trừ phần chi phí đã khai báo riêng ra khỏi số đo cơ sở để tránh tính hai lần. Đo RAM đỉnh kể cả thư viện. Dự tính thời gian của cả cảnh theo mili giây. Đặt giới hạn dựa trên máy hiện tại, chừa bộ nhớ cho hệ thống. Đo dung lượng cả tệp thô tạm thời lẫn dữ liệu giữ lại. Bộ giải cộng RAM đỉnh của từng hàng đợi và cộng bảo thủ disk_mb của các cảnh, đơn vị MiB. Giới hạn credits không cấp quyền chi tiêu.

### Phim thử có bằng chứng

Mỗi phương án dùng một clip riêng. Ví dụ cấu trúc cho clip thử dài một giây của cảnh 01. S là thư mục skill và P là dự án. Gọi từ môi trường dựng thông thường.

```sh
python S/scripts/pilot_review.py P qa/banner-sim.mp4
```

Lấy nguyên các trường clip, clip_sha256, size, fps, frames từ kết quả. Bổ sung các trường bên dưới vào cùng tệp qa/banner-sim.json. window tính theo giây tuyệt đối trong phim. Tên option phải trùng lựa chọn. Điểm và nhận xét trong ví dụ chỉ minh họa.

```json
{"shot":"01","option":"banner-sim","window":[0,1],"realism":4,"smoothness":5,
 "finding":"Neo cờ đứng yên. Nếp vải phản ứng trễ hợp lý. Mép vải hơi nhạt khi soi."}
```

Bắt buộc có hồ sơ khi so từ hai lựa chọn khả thi hoặc bật lớp vật lý. Dự án cũ còn một lựa chọn đơn giản có thể giữ pilot dạng mô tả. Kiểm tra thời gian đều, số hình, kích thước, dấu nhận diện nội dung, cửa sổ chung và điểm 3–5. Thay clip, đổi đánh giá hoặc đổi định mức phải lập lịch lại. Không đổi nhãn cùng clip thành hai phương án.

### Ví dụ trong MotionPlan.json

```json
{"allocation":{
  "workers":2,"deadline":18000,"mb":2400,"disk_mb":900,"credits":0,
  "choices":{"01":[
    {"name":"banner-local","time":6200,"mb":640,"disk_mb":5,"credits":0,
     "effects":["wind","matsynth","cloth"],"cast":{},
     "physics":{"cloth":{"B1":"local"}},
     "quality_ok":true,"pilot":"qa/banner-local.json"},
    {"name":"banner-sim","time":11700,"mb":980,"disk_mb":400,"credits":0,
     "effects":["wind","matsynth","cloth"],"cast":{},
     "physics":{"cloth":{"B1":{"physika":"fx/banner.npz"}}},
     "quality_ok":true,"pilot":"qa/banner-sim.json"}
  ]}
}}
```

Chọn mọi cảnh trong choices. Mỗi lựa chọn giữ đủ effects đang bật theo Techniques.json. cast bao phủ đúng các vai với code, gnm, mocap_gnm, isolated_take hoặc flow_cutout theo quyền và bộ chọn. Khi có lớp vật lý, gắn từng mã với local hoặc tệp Physika riêng trong dự án. Đọc [hướng dẫn gắn nguồn vào khung hình](physika.md). Nếu chỉ có một cách hợp lệ cho B1, giải thích cách còn thiếu trong allocation bằng `"physics_review":{"cloth":{"B1":"Mép cờ bị xuyên trụ trong bản mô phỏng ở giây 0,7"}}`. Mã là duy nhất xuyên suốt phim.

Chạy `python S/scripts/techniques.py P` để tạo WorkPlan.json lần đầu. Khi sửa số liệu chạy `python S/scripts/work_plan.py P`. Đọc queue theo worker và start, chuẩn bị đúng nguồn, cập nhật Doi-chieu.html bằng inspection.py rồi kiểm preflight trước khi duyệt kế hoạch. Khi áp dụng timeline, giữ đúng thứ tự hình trong phim. Sau ghép, xem lại toàn phim ở 1× qua các bước motion, art, final.

Bộ giải chạy một luồng, tối đa ba giây cho các lượt tối ưu. OPTIMAL là tối ưu theo dữ liệu đầu vào. FEASIBLE chưa chứng minh tối ưu. Khi thiếu bộ giải hoặc hết hạn chưa có đáp án, phương án dự phòng xét các tổ hợp nhỏ, ghép nhóm dài trước rồi kiểm các giới hạn. HEURISTIC có thể bỏ sót lịch tốt hơn. Nếu không có lịch an toàn, dừng trước khi gọi công cụ và kiểm lại số đo. Không tự nâng ngân sách.

Cài tùy chọn vào môi trường riêng để tránh xung đột với thư viện đo dáng. Có thể đặt `VIDEOART_PLANNER_PYTHON` trỏ tới trình Python riêng. Nếu không có, công cụ tìm ở đường dẫn dưới đây rồi thử Python hiện hành.

```sh
uv venv --python 3.12 "$HOME/.local/share/video-art/planner"
uv pip install --python "$HOME/.local/share/video-art/planner/bin/python" ortools==9.15.6755
```

## Giữ lỗi cũ trong bộ thử

Cách đánh giá vận dụng [agent-opt của Microsoft](https://github.com/microsoft/agent-lightning/blob/3c7741de4d2e5cc67878c28ac2b1f9729bd2b739/skills/agent-opt/SKILL.md). Chạy khi thay đổi skill hoặc cách kiểm. Tách ngân sách thử cải tiến khỏi chi phí dựng từng phim. Không huấn luyện mô hình hay gửi phim đi.

1. Chuẩn bị `bench.json` ở thư mục kiểm thử riêng. Giữ các đoạn đã xác nhận sai và các đoạn sạch tương ứng. Ghi cả các vùng phải trả về `review` vì bị che. Một phim chỉ thuộc một nhóm. Đặt `max_trials` và `max_seconds` trước khi thử. Số giây là trần chấp nhận mỗi lần đánh giá, kiểm sau từng mẫu. Dùng `dev` để điều chỉnh. Chỉ mở `holdout` một lần cho bản cũ và một lần cho ứng viên đã chốt, theo từng chế độ.
2. Khóa dữ liệu bằng `python S/scripts/agent_opt.py freeze bench.json`. Ảnh và phim riêng ở lại trên máy. Mỗi `check` có cấu trúc như một mục trong MotionChecks.json. Các clip tham chiếu nằm bên trong thư mục bộ thử.
3. Chạy `python S/scripts/agent_opt.py run bench.lock.json auto dev` trên bản gốc rồi bản sửa. Lặp lại với `director`. Chỉ thay một yếu tố ở mỗi vòng. Lệnh ghi báo cáo theo lần chạy và kiểm lại mã băm của phim. Một lần lỗi cũng dùng một lượt.
4. Chạy `python S/scripts/agent_opt.py compare bench.lock.json OLD.json NEW.json` trên hai báo cáo cùng chế độ và nhóm. Giữ ứng viên cải thiện ít nhất một ca phát triển, không làm hỏng ca cũ, không bỏ lọt lỗi xác nhận và đạt toàn bộ nhóm để riêng. Nếu kết quả xấu đi, giữ bản đã duyệt và ghi lại lý do. Tách kết quả trên cảnh dùng để đặt ngưỡng khỏi bằng chứng trên phim mới. Đây là đánh giá bộ phát hiện. Nó không thay thế việc xem phim ở 1×, kiểm độ tự nhiên và thử các mốc duyệt với trình dựng.

```json
{"max_trials":3,"max_seconds":60,"cases":[
  {"name":"cloud-right","split":"dev","expected":"pass","video":"ridge.mp4",
   "check":{"shot":"01","id":"M1","role":"clouds","test":"drift","window":[0.3,1.7],"box":[0.2,0.3,0.55,0.6],"direction":[1,0],"degrees":35,"limits":[0.3,8]}},
  {"name":"bending-rail","split":"holdout","expected":"fail","video":"rail.mp4",
   "check":{"shot":"02","id":"R1","role":"structure","test":"rigid","window":[0.2,1.8],"box":[0.25,0.6,0.5,0.8],"limits":[0,2]}}
]}
```

## English quick start

The agent reviews visible objects, fills both drafts from `techniques.py PROJECT --init` and defines short in-shot checks before changing the scene. For an existing technique sheet, use `--checks`. Multi-shot films and films of at least 15 seconds require a motion contract. Use normalized boxes, absolute seconds and limits calibrated to the shot. Review moving subjects independently from protected geometry. Each encode produces a local HTML strip and a JSON record linked to the film and inputs. Both modes block failed or inconclusive checks. Director also requires the two real approvals. Check the whole film at normal speed.

Use `--frames 2` with work_plan.py for a frame estimate only. Supply `allocation` only after measuring alternatives. The optional solver selects eligible preparation methods within memory, time and credit limits. A validated fallback is available. For a workflow change, freeze labeled clips with agent_opt.py, evaluate both versions on identical development cases, and reserve unseen films for final evaluation. Keep the current approved workflow if any previously correct case regresses.
