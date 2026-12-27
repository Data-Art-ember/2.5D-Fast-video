# Lập lịch trước khi dựng và kiểm thử khi thay đổi quy trình

## Chọn phương án

Bắt đầu bằng [vùng và mục tiêu chuyển động](motion-control.md). Agent chọn phương pháp cho từng vai, bề mặt và lớp thời tiết theo brief. Hai kỹ thuật có thể đi cùng nhau. Giữ các lựa chọn đã đáp ứng chất lượng, quyền dùng nguồn và yêu cầu ngoại tuyến. Không dùng điểm thẩm mỹ tự đặt làm giá của một kỹ thuật.

Một cảnh đơn giản dùng bộ chọn có sẵn. Với nhiều cảnh, nếu chỉ biết số khung, chạy `python S/scripts/work_plan.py P --frames 2` để ước tính hàng đợi chuẩn bị với hai tiến trình. Đây là số khung, không dùng làm số mili giây. Các góc dùng chung một bộ tệp diễn ở cùng hàng đợi.

Khi có nhiều phương án hoặc tài nguyên phải chia sẻ, đo đoạn ngắn cùng kích thước trước. Tính thời gian dự kiến cho toàn công việc của mỗi cảnh, RAM đỉnh gồm cả thư viện và chi phí nguyên cùng đơn vị. Để dư RAM cho hệ thống. Agent tự chuẩn bị mục `allocation` trong `MotionPlan.json` khi có đủ dữ liệu. Ví dụ dưới đây minh họa cấu trúc cho một cảnh sau khi thử. Số chỉ là ví dụ.

```json
{"allocation":{
  "workers":2,"deadline":18000,"mb":2400,"credits":0,
  "choices":{"01":[
    {"name":"ridge-local","time":9600,"mb":920,"credits":0,
     "effects":["wind","reeds","matsynth"],"cast":{"A1":"gnm"},
     "quality_ok":true,"pilot":"qa/ridge-local.json, 48 frames at 720p"}
  ]}
}}
```

Mỗi cảnh cần có lựa chọn riêng. `time` và `deadline` tính bằng mili giây, `mb` tính bằng MiB. `effects` phải khớp các kỹ thuật đã chọn cho cảnh. `cast` ghi cách dựng từng vai trong cảnh. Mã là `code`, `gnm`, `mocap_gnm`, `isolated_take` hoặc `flow_cutout` theo bộ chọn hiện có. Chỉ ghi `flow_authorized` bằng true khi đã được phép. Kế hoạch không thay thế quyền dùng dịch vụ. Các số đo và đánh giá `quality_ok` do agent chịu trách nhiệm đối chiếu với bằng chứng thử.

`python S/scripts/techniques.py P` tự tạo `WorkPlan.json` nếu có allocation và chưa có lịch. Khi sửa định mức, chạy `python S/scripts/work_plan.py P` để tính lại trước khi lập trang đối chiếu và duyệt kế hoạch. Thực hiện các lựa chọn trong `queue` theo `worker` và `start` khi chuẩn bị nguyên liệu, kiểm nguồn và dựng từng cảnh. Trình xuất phim vẫn ghi khung theo đúng thứ tự. Không dùng lịch này để tự động gửi dữ liệu, mua lượt hay đổi cảnh đã được duyệt.

Bộ giải [OR-Tools CP-SAT](https://github.com/google/or-tools) ưu tiên ít chi phí trong thời hạn rồi giảm thời gian hàng đợi dài nhất. Tổng đỉnh RAM của các hàng không vượt ngân sách. Giải tối đa 3 giây, một luồng. `OPTIMAL` có nghĩa là tối ưu theo số liệu đầu vào. `FEASIBLE` là phương án hợp lệ. Khi thiếu bộ giải hoặc hết hạn chưa có đáp án, xếp nhóm dài trước và kiểm lại mọi giới hạn. `HEURISTIC` có thể bỏ sót phương án tốt hơn. Nếu chưa tìm được lịch an toàn, dừng trước khi gọi công cụ. Không tự nâng ngân sách.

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
