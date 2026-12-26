# Dưới mưa thành Huế · V1 đến V8

Bản chốt V8 dài 40 giây, 24 hình/giây. Giữ năm cảnh trong [bộ ảnh đối chiếu](gallery.md). Đây là phim 2.5D. GNM Body V4 tính vị trí 64 khớp trên cơ thể mẫu. Chỉ một số góc khớp có dữ liệu điều khiển. Tư liệu người thật, mô hình cơ thể và phần vẽ bổ sung có vai trò khác nhau.

| Vòng | Triệu chứng và thay đổi | Quy tắc dùng lại |
|---|---|---|
| V1–V2 | Tranh dễ thành cảnh giới thiệu công trình. Người ít cử động, nghiêng mình mà chân ở nguyên chỗ. | Chọn một việc cho từng người ngay trong tranh. Vẽ đủ khoảng đi, sàn, hướng sáng, điểm đặt chân. |
| V3 | Có đường đi nhưng tay dang cứng, chân bước tại chỗ khi đi sâu vào hiên. | Kiểm tỷ lệ theo điểm tụ. Đặt chân trụ theo nền. So quãng đi của thân với sải chân theo chiều cao chiếu. |
| V4 | Giảm bước vội và chỉnh phối cảnh. Dữ liệu hông chưa cho biết tay cầm vật thế nào. | Phân vai, tách nhịp người lớn và trẻ. Khi dắt nhau giữ khoảng cách trong tầm tay. |
| V5 | Sóng chung làm tán tùng, cành đào và nền dợn cùng nhau. Dùng thử toán khớp GNM trên chuỗi ngắn. | Tách đầu cành, khóa gốc. Ghi rõ bộ giải khớp tự dựng hay GNM Body đã chạy. |
| V6 | Tách toàn bộ tán cây, bổ sung mưa chạm lá. Dùng ba clip riêng và GNM Body. | Chỉ lấy các chi nhìn thấy rõ. Tay cầm đèn lấy từ một clip, bước chân lấy từ clip khác. |
| V7 | Thêm xoay lồng ngực, chia tay áo ở khuỷu và cho đèn trễ sau tay. Mưa làm rụng bảy cánh đào. | Hai đoạn tay nối tại khuỷu. Dùng một điểm chung cho cổ tay và quai. Bóng sáng theo vị trí đèn. Số cánh tùy cảnh. |
| V8 | Nâng đèn từng làm nhịp đi giảm còn 0,40 bước/giây. Đã tách nhịp đi khỏi cử chỉ. | So từng cửa sổ 0,5 và 1 giây trên tất cả nhân vật. Đo lại sau khi ghép cảnh. |

Nhịp tính từ pha chân trong mã dựng, cùng giây ở hai bản. Áo xanh giây 2–3 từ 0,93 lên 1,17. Hành lang 27–28 từ 0,40 lên 1,07. Giây cuối mẹ từ 0,66 lên 1,10 và bé từ 0,89 lên 1,62. Cả hai bản có 960 mốc hình đúng. Không dùng số này làm chuẩn cho phim khác.

## Trước khi vẽ và trước khi dựng

1. Chọn từng phong cách theo [gallery.md](gallery.md). Chạy `python S/scripts/preflight.py --show night` với S là thư mục skill. Mở bằng công cụ xem ảnh **từng đường dẫn trả về**, kể cả private nếu có. Ghi nhận xét cụ thể từng ảnh với tên tệp trong MotionPlan.json. Đem một nhận xét về khoảng trống, tỷ lệ người và nguồn sáng vào ArtDirection.md. Kiểm lại tranh tạo ra bên cạnh các ảnh đã chọn.
2. Sau kiểm kê và Prompt.md, agent tự lập MotionPlan.json trong thư mục dự án P. Mỗi người một ID theo cảnh, có hành động, điểm tiếp xúc, nguồn khớp. Không để người dùng tự điền. Chọn mẫu theo việc cần làm. Trước khi dùng mẫu thay thế, thử thư viện, kiểm tra môi trường và tìm clip phù hợp nếu tư thế thiếu. Đừng chờ người dùng nhắc đến MoCap. Nếu không dùng được, nêu cụ thể nguyên nhân, cách thay và kiểm thử. Không tự nhận đã chạy model khi chỉ dùng mẫu lưu.
3. Sau bản thử, xuất pha bước thật từ chính hàm dựng cho từng khoảng đi liên tục. Tên tệp tương đối với P. Tách khoảng nghỉ có chủ ý. Báo động nếu tốc độ lệch trên 25% trung vị, đây là ngưỡng rà soát. Với thay đổi có chủ đích, ghi mốc và lý do trong intentional_change. Cảnh ngắn dưới nửa giây cần ghép thêm mẫu đệm của cùng bước cho phép đo. Với các vai đứng yên có lý do, ghi fallback và test.
4. Chạy `python S/scripts/preflight.py P` trước khi dựng đầy đủ, kể cả khi dùng bộ dựng riêng. scripts/render.py gọi cùng kiểm tra khi gặp Prompt.md hoặc MotionPlan.json. Chỉ dùng --legacy cho dự án trước Workflow 3. Kiểm tra này không đọc được ý định hay tự xác minh ảnh đã được xem. Không dùng tên tệp hoặc một ghi chú chung để thay cho nhận xét.
5. So bản toàn và bản cận ở các mốc 0–2 s, 2–4 s, lúc đổi động tác và cuối từng cảnh. Đo vị trí thân trên MP4 thật đối chiếu pha chân. Phân biệt giảm kích thước do phối cảnh với giảm nhịp. Kiểm mốc thời gian bằng ffprobe. Xem ở 1× nếu có thể. Giải mã có hẹn giờ hoặc xem ảnh trích phải báo đúng phương pháp. Tự sửa lỗi thấy được rồi chạy lại.

Ví dụ rút gọn V8 cho dự án cũ. Với Workflow 3 xem [cách chọn một nguồn chính](hoi-an-motion.md) và [hồ sơ hiện tại](workflow3.md). Với hướng có ảnh, thay custom bằng night, wide hoặc close và dùng mỗi tên tệp làm khóa, nhận xét làm giá trị. Nhiều phong cách đặt trong cùng styles. Với cảnh vắng người dùng actors rỗng và empty_cast_reason ở cấp gốc.

```json
{"fps":24,"styles":{"custom":{"intent":"Theo ảnh gốc, giữ mặt hồ tối dưới hiên."}},
 "actors":[{"id":"hall-A","action":"Đi dọc hiên, nâng đèn khi qua cột","contacts":"Gót trên gạch, quai ở tay trái","walking":true,"sources":["hall-combined.npz"],"intervals":["hall-A.npy"]}]}
```

## Dùng thư viện

Đưa S/scripts vào PYTHONPATH. Tính một lần cho từng vai, lấy mẫu theo thời gian tuyệt đối. Ví dụ sau dùng dữ liệu do GNM giải sẵn. Pha phải trùng với pha dùng điều khiển chân trong phim.

```python
import numpy as np
from videoart import profile, beat, Walk, sleeve_map
walk,_ = profile('adult')
hand,duration = profile('lamp')
ground = Walk([(0,300,110),(180,300,110)],stride=.16,stance=1.32)
def pose(t):
    b = beat(t,1.07)
    joints = walk(b)
    wrist = hand(min(duration,t))
    foot_pose = ground.pose(b)
    return b, foot_pose, joints, wrist
np.save('hall-A.npy', [pose(j/24)[0] for j in range(192)])
```

Dùng profile('child') cho bé. Chọn độ dài đường và số bước để b nằm trong ground.beats, tránh giữ hình cuối. Hai cột đầu điều khiển nghiêng và xoay vai, 2–3 là chiều sâu khuỷu và cổ tay phải, 4–5 là tay trái theo hai trục, 6–9 là chiều sâu khuỷu và bàn tay hai bên, 10–13 là gối và bàn chân. Chuẩn hóa theo vai. Điều chỉnh chiều và biên độ khi chiếu. Dùng sleeve_map(a,b,p,q,width_scale) cho cánh tay trên và dưới, nối ở cùng khuỷu. Đây là ma trận 2×3 cho cv2.warpAffine. Đặt quai ở cổ tay, cho thân đèn trễ, tính lại vệt sáng từ đèn. Khi khuỷu khó, dùng reach3d với hướng gập liên tục.

### Động tác chưa có

Dùng video có quyền truy cập và đúng góc nhìn. Chọn người và đoạn nhìn rõ, kiểm tra tay chân bị che, chuyển ID và điểm chạm. Cần Python 3.12, NumPy, OpenCV, MediaPipe, pose_landmarker_lite.task và gnm.shape.gnm_numpy từ [Google GNM](https://github.com/google/GNM/tree/69a73d4e70c0daacdb2af9e71cc8e52260868781). Model Body V4 có thể tải khi gọi lần đầu. Chỉ cần môi trường này khi trích mới. Dùng môi trường riêng. Chạy từ thư mục dự án.

```sh
python "$S/scripts/capture_body.py" source.mp4 pose.task actor.npz --end 150 --stride 2 --crop 0 1 --trim 3 67
```

end đếm khung nguồn, trim chọn mẫu sau khi theo dõi, điểm cuối không lấy. crop là phần ngang từ 0 đến 1. Dùng --arms-only khi chân khuất. Đặt tên actor.npz vào sources. Nạp np.load(...,allow_pickle=False), dùng cycle(data['signals']) cho đúng một chu kỳ hai bước đã cắt hoặc gesture(data['signals'],seconds) cho cử chỉ đơn. Kiểm tra thời gian nguồn trong time. Mẫu GNM có tỷ lệ mặc định, cần khớp lại tỷ lệ theo tranh. Kiểm pha, đừng chiếu tọa độ thô thẳng lên nhân vật.

### Gió và mưa

Dùng Branches khi tách được nhánh. Với một ảnh phẳng, tạo mặt nạ 0–1 khóa thân, đất, trời và kiến trúc. canopy(mask,tips,seed=7) nhận từng (x,y,bán kính ngang,bán kính dọc,độ mềm tính bằng pixel,tần số Hz). Gọi hàm trả về với (t,gust) để nhận dx,dy. gust nhận giây địa phương, kể cả trước 0. Remap bằng X-dx, Y-dy. Chỉ dịch chuyển tán đã chọn, không uốn nền.

Dùng weather.fall cho hạt rơi, impacts cho mặt nước. Từ một lần chạm lá thật, lấy vị trí đầu lá đã dịch và gọi rain_contact(at,(x,y),floor,kind='drip',seed=...) một lần. Lấy trạng thái tại t. Trước va chạm trả None. strike tạo tia nước, fall tạo giọt, settled kết thúc giọt và dùng ring tại cùng tọa độ nếu là nước. Cánh hoa dùng kind='petal', giữ trên gạch sau khi rơi. Chỉ chọn một số chùm và một số lần chạm, tách hạt giống, tránh xuyên mái hoặc bắn vòng trên nền khô. Gió có thể cuốn cánh khô đi xa. Mưa chủ yếu kéo cánh ướt xuống, thời gian lưu ở cuống và độ đảo khác nhau.
