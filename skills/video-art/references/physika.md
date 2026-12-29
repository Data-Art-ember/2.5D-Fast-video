# Physika trong cảnh 2,5D

Khi kiểm kê, tách từng hiệu ứng nhìn thấy thành một mã. Trong MotionPlan.json, bổ sung vào object_traits theo đúng mã của Inventory.md. Nhãn mới cộng vào các gợi ý từ ảnh và mô tả. Kiểm cả gió, vật liệu và vùng có thể lặp hoa văn. Xử lý gợi ý sai theo [kiểm chuyển động](motion-control.md).

```json
{"object_traits":{"banner":["cloth","wind"],"wick":["flame"],"joss":["incense"],"tap":["liquid"]}}
```

Chạy `python S/scripts/techniques.py P --init` một lần hoặc bỏ --init khi đã có bảng. Mỗi dòng physika_probe là đề xuất theo mã và cảnh. Khi hiệu ứng quan trọng, thử đoạn ngắn trước khi chốt. Ghi vào tầng 8 mã, nguồn mô phỏng, cách gắn, kết quả bật/tắt và lý do nếu bỏ qua. Cảnh chỉ có mây trôi, hồ phản chiếu xa hay áo đã chuyển động trong Flow có thể dùng lớp sẵn có. Tránh tạo chuyển động hai lần.

## Chạy thử cục bộ

S là thư mục skill, P là dự án. PK là đường dẫn Python của môi trường [Physika](https://github.com/voyager-so/physika) riêng có NumPy. Trên máy dựng này tìm Physika/.venv/bin/python trong thư mục làm việc Video 3D. Đã thử 0.4.2 với Metal. Kiểm tra GPU trước khi thử vải. Không tự cài thêm khi thiếu. Không cần Blender hay USD.

```sh
"$PK" -c 'import physika,numpy'
"$PK" "$S/scripts/physika_bake.py" lamp "$P/fx/lamp.npz" --frames 24 --fps 48
```

Đổi lamp và tên tệp tương ứng. Mặc định 24 hình/giây. Đặt --fps theo phim, nhất là cho nước. Thử tối thiểu 4 hình, giới hạn mỗi lượt là số lớn hơn giữa 192 và 8 lần tốc độ hình. Đo trước trên một đoạn ngắn. Đo dung lượng trống trước khi tăng thời lượng. Dữ liệu thô của một cảnh lửa lớn có thể chiếm nhiều GB. Lệnh dọn riêng bộ nhớ tạm .vsim sau khi xuất, từ chối ghi đè. Dùng lại tệp đã có khi thông số khớp.

| Mẫu | Cách dùng trong hàm dựng từng hình |
|---|---|
| cloth | vertices[i] là lưới lụa 39 × 11 điểm XYZ. Neo hàng đầu lên thanh treo, chiếu từng tam giác và áp hoa văn. Đồng bộ hướng gió với mây. Mẫu này dành cho cờ treo. |
| lamp | field[i] là ảnh cường độ 160 × 128, đặt giữa cạnh dưới tại bấc. Tô lõi vàng nhạt, làm mềm quầng. Dùng power[i] đã làm mượt để hắt sáng lên mặt và tay áo theo khoảng cách, giới hạn bằng mặt nạ. |
| incense | Chỉ lấy mật độ khí từ nguồn cháy gỗ để giả lập nhang. Đặt đáy field tại đầu nhang, giảm độ đục dần theo chiều cao. Đây là mô phỏng gần đúng. |
| water | Đọc từng cặp v0_0 và f0_0 theo dạng v{hình}_{mặt} và f{hình}_{mặt}. Chiếu đỉnh và tô tam giác theo chiều sâu. Mẫu là vòi nước chảy vào bể có vật cản. Hình dạng lưới thay đổi nên không nối các đỉnh qua thời gian. |

Ví dụ gắn độ sáng vào cảnh. Nạp một lần ngoài vòng dựng. Chọn đoạn sau lúc bắt lửa và kiểm tra điểm nối nếu cần lặp.

```python
import numpy as np
with np.load(path, allow_pickle=False) as take:
    field, power = take["field"], take["power"]
    fps = int(take["fps"])
scale = max(float(np.percentile(power, 95)), 1e-9)

def lamp_at(t):
    i = min(len(power)-1, max(0, round(t*fps)))
    glow = power[max(0,i-1):i+2].mean()/scale
    return field[i], float(np.clip(glow, 0, 1))
```

Dùng cùng đồng hồ với camera và nhân vật. Ở 48 fps nội suy cường độ giữa hai mẫu. Xem đoạn khó nhất khi bật và tắt lớp, kiểm điểm neo, hướng gió, viền, nhấp nháy và che khuất. Chỉ báo đã dùng Physika khi cảnh đọc dữ liệu thật và kết quả thấy được trên phim. Tệp npz riêng chưa chứng minh điều đó.

## Nối lựa chọn vào phim

Ở Techniques.json giữ sáu kỹ thuật cũ cùng các lớp vật lý mà cảnh có. Khi đã chọn một lớp vật lý, chuẩn bị clip thử theo [lịch và bằng chứng](planning-and-regression.md). So từng lớp với cách cũ tương ứng rồi đo lại cả tổ hợp. Các cặp là cloth.panel và cloth, smoke và incense, fire và lamp, Water và water. Khi không có phương án phù hợp, ghi rõ lý do rồi xử lý các lớp còn lại.

Sau khi có WorkPlan.json, khởi tạo PhysicalLayer một lần cho mỗi mã. Lúc dựng, gọi draw với thời gian tính từ đầu đoạn nguồn, hàm cũ và hàm vẽ từ dữ liệu mô phỏng. Hai hàm vẽ trực tiếp lên hình hiện hành. Ví dụ sau dùng hai hàm vẽ theo cảnh do agent cung cấp.

```python
from videoart.physics import PhysicalLayer

flag = PhysicalLayer(".", "01", "cloth", "B1")

def draw_flag(rgb, seconds):
    flag.draw(seconds,
              local=lambda: draw_panel(rgb, seconds),
              simulated=lambda sample: draw_mesh(rgb, sample["vertices"]))
```

Nguồn local chỉ gọi hàm cũ. Nếu chọn Physika, đặt đúng tệp đã khai báo vào dự án trước khi duyệt. Dữ liệu lửa và nhang có field, power. Nước có meshes gồm các cặp đỉnh và mặt. Dùng tốc độ hình gốc ít nhất bằng tốc độ đầu ra cho nước vì lưới có thể đổi số đỉnh. Hàm không tự lặp khi hết đoạn. Khi cần lặp, xử lý và kiểm điểm nối trước. Mỗi lần kiểm, trình dựng tắt từng mã vật lý độc lập và đòi thay đổi thấy được tại vùng đã khai báo. Nếu thiếu ảnh hưởng hoặc kết quả không lặp lại được ở cùng mốc, kiểm tra nguồn, đồng hồ và điểm neo.
