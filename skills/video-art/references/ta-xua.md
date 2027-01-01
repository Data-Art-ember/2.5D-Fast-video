# Tà Xùa · Chân Trời V2 và quy trình Auto

Nếu người dùng muốn chạy một lần ra phim, agent tự hoàn thành các vòng dựng và kiểm tra trong [Workflow 3](workflow3.md). Giữ quyền duyệt khi người dùng chỉ định Director hoặc yêu cầu dừng ở một mốc. Không tự gửi ảnh ra ngoài, phát sinh lượt tạo có phí hay đăng phim khi chưa có quyền.

## Tự chọn theo hình và mục tiêu

Đọc brief --> xem từng hình ở cỡ xuất --> kiểm kê theo góc --> chọn kỹ thuật --> thử đoạn khó --> dựng các mức --> kiểm phim nén. Không chờ người dùng gọi tên thư viện. Dùng tiêu chí chất lượng trên hình và giới hạn của người dùng để quyết định.

| Dấu hiệu | Việc agent làm | Cách phát hiện lỗi |
|---|---|---|
| Cần ghép lớp đã tách hoặc sửa một phần bản cũ | Ưu tiên dùng lại lớp. [Chọn cách kiểm ghép](compositing.md) theo mặt nạ, phim chuẩn và phần nền lộ ra. Đo chi phí cộng thêm. | Kiểm viền quanh tóc, tay, đạo cụ và sai khác ngoài vùng sửa sau khi nén. |
| Mặt đất, gỗ, đá có chiều sâu hoặc đổi sáng | Thử [Matsynth](matsynth.md) trên vùng nhìn rõ. Neo pháp tuyến, độ nổi và độ nhám theo bề mặt, có thể dùng cả ở nền tĩnh khi ánh sáng thay đổi | So cùng khung với bề mặt phẳng. Vân trượt theo màn hình, bóng trên trời hoặc độ bóng như nhựa đều cần sửa |
| Vân có thể lộ ô lặp, mây phủ rộng | Thử Synth-6K B5 trên mẫu chi tiết sạch. Với vật liệu, trộn các kênh bằng cùng trọng số. Giữ nguyên hạt giống khi máy di chuyển | So với lát lặp thường ở cùng tốc độ, kiểm đường ghép, độ tương phản và dịch đúng một bước ô. B5 xử lý lặp không gian. Gió điều khiển vận tốc |
| Cành, cỏ, lau, sương, hơi | Dùng một đồng hồ gió theo giây phim. Chiếu hướng gió sang góc máy mới. Cành dùng Branches, lúa dùng Grain. Với bông rõ, tách ảnh bông khỏi nền, bù phần khuất và dùng Reeds bẻ từng lưới | So cùng mốc khi gió tới, mạnh và lắng. Trừ máy, đo đá, gốc, đường và đầu ngọn riêng. Nếu cả bụi dợn cùng lúc, kiểm mặt nạ và neo trước |
| Biển mây và mây tràn đèo | Tách hai vùng, loại núi và vật che. Cho mây xa trôi ngang, nâng hạ nhẹ. Giới hạn độ rơi ở vai đèo | Đo dịch ngang và dọc riêng. Nếu như nước đổ, giảm thành phần dọc ở đèo. Không tăng tốc cả cảnh |
| Cờ treo, nhang, lửa đèn, dòng nước | So cloth.panel, smoke, fire, Water với [Physika](physika.md). Kiểm gió, độ sâu và vật liệu đi cùng. Dùng [lịch theo chất lượng](planning-and-regression.md) | Tắt từng mã ở hai mốc. Kiểm điểm neo, khói bật ra từ nguồn, ánh hắt và nhịp nước |
| Người diễn phức tạp khi máy tiến gần | Khi không có clip phù hợp và được phép, dùng [Flow V10](flow-v10.md). Giữ clip có sẵn, GNM, MoCap, bảng nhiều ô và Pencil trong phạm vi phù hợp | So viền, bàn chân, đạo cụ, khớp và bóng ở cả cỡ xa và gần |
| Cảnh nhiều lớp, nhiều khung | Dùng [cách tính trước của Nanolize](efficiency.md), [GPU](gpu.md) hoặc [WebGL](webgl.md) theo nhu cầu. Giữ lớp động trên thời gian thật | So với bản gốc cùng mốc và kiểm chuyển động liên tiếp sau khi tối ưu |
| Ly nóng hoặc ấm trà | Mỗi miệng một đường bám theo tay. Kiểm màu gốc, viền ly và hơi dính vào mặt nạ. Thay hơi bị cắt cụt bằng hơi mềm có quán tính | So từng khung khó qua tay và vật che trên nền sáng, tối. Hơi phải bắt đầu ở miệng ly, tan dần, không bám theo đầu người |
| Người có hành động đọc rõ | Ưu tiên phần diễn đã tách và được phép theo [phương án B](composite-b.md), kể cả bước chân nhỏ còn nhận ra. Giữ đồng hồ chung cho người tương tác | So vệt tay, chân và vật cầm ở cỡ xuất. Tránh áp thêm xương lên chuyển động đã có |
| Người xa hoặc cần điều khiển khớp, yêu cầu chỉ dùng code | Thử mẫu khớp đúng hành động, kể cả visitor cho đi bộ. Nếu thiếu và có nguồn phù hợp, [đo MoCap rồi dùng GNM](measured-motion.md). Khóa điểm trụ và kiểm khớp thật sự ảnh hưởng hình | Tách nguồn đo mới, mẫu lưu, khớp giải từ dữ liệu và mã hỗ trợ. Không gọi mọi tệp XYZ là MoCap. Tôn trọng yêu cầu loại GNM, MoCap hoặc hình từ clip |

Đọc [cách đặt vùng kiểm tra](motion-control.md). Nếu một vùng vừa có gốc cỏ vừa có lối đất, bổ sung nhiều thuộc tính trong MotionPlan.json. Tạo ô kiểm riêng cho từng ly, tách ngọn khỏi gốc và lấy mốc theo máy cho mây. Chốt ngưỡng trước khi so phương án. Đoạn bên dưới hướng dẫn phần Techniques.json, cần làm tiếp MotionChecks.json cho cả hai chế độ.

## Lập bảng ngay sau kiểm kê

Trong Inventory.md, dùng loại cụ thể khi có thể. Ví dụ `reeds`, `grass`, `tree`, `cloud`, `cloudfall`, `steam`, `material`, `tiled`, `terrain`. Giữ `human` và `animal` cho từng vai chuyển động. Tách hai ly thành hai mã nếu cần kiểm độc lập. Cảnh tĩnh giữ nguyên. Từng người chuyển động cần khai `moving: true`, `clear` theo kích thước thật và `source_review` nêu căn cứ chọn hoặc bỏ lớp diễn, mẫu, MoCap và GNM. Có thể khai cờ trong cấu hình flow của vai.

Khi chỉ dùng tài nguyên tại máy, đặt `"offline": true` ở cấp gốc MotionPlan.json, cùng cấp với `"workflow": 3`, `"mode": "auto"` và `"motion_policy": "B"`. Có thể tái sử dụng clip cục bộ đã được phép. Nếu người dùng yêu cầu chỉ dùng code, thêm `"code_only": true` để loại cả điểm ảnh từ clip. Chỉ đo chuyển động từ nguồn hợp lệ khi phù hợp yêu cầu. Trước khi quyết định thiếu nguồn, tìm ảnh, clip, mẫu diễn, bản đồ và mô hình đã có trong dự án, thư viện được phép và môi trường cục bộ.

Sau khi đã có MotionPlan.json, chạy từ thư mục bất kỳ, thay S và P bằng đường dẫn thật.

```sh
python S/scripts/techniques.py P --init
```

Lệnh tạo Techniques.json một lần, gợi ý theo loại đối tượng và in tuyến chuyển động cùng nguồn hiện có của từng vai. Agent xem lại ảnh, chủ động điền tất cả ô trống, bổ sung mã khi loại chung như detail chứa cả hơi hoặc cỏ. Không suy ra cảnh thiếu đối tượng chỉ vì tên loại chưa khớp. Nếu đổi góc, thêm hoặc bỏ hàng tương ứng. Không ghi đè bảng khi tiếp tục.

Ví dụ một hàng sau khi agent đã xem cảnh và thử vật liệu.

```json
{
  "S02": {
    "probe": [7.75, 9.25],
    "wind": ["L", "R", "C"],
    "reeds": "Hiên lát gỗ, bông lau nằm ngoài khuôn",
    "clouds": ["C"],
    "steam": ["L", "R"],
    "matsynth": ["B"],
    "synth6k": ["C"]
  }
}
```

Dùng mã trong đúng góc. Hai mốc là giây tuyệt đối trong góc, tại lúc có thể đọc hiệu ứng, tránh che khuất và chuyển cảnh. Mỗi mục nhận danh sách mã hoặc lý do cụ thể ít nhất 12 ký tự. Nếu chỉ vài mã đủ điều kiện, ghi các ngoại lệ ở tầng 8 và trong [omitted](motion-control.md). Khi thêm nhãn vật lý, thêm trường đúng tên cloth, incense, flame hoặc liquid cho riêng cảnh có nhãn đó. Khi thiếu bộ bản đồ, mẫu diễn hoặc quyền truy cập, thử tài nguyên hợp lệ sẵn có trước. Ghi phương án thay thế và kiểm tra. Không tự tải gói lớn hoặc coi thư viện có sẵn là đã sử dụng.

## Bằng chứng trong cảnh

Gọi các [hàm dựng](library.md#chan-troi) trước khi ghép chữ. Tại mỗi lần vẽ, bật và tắt được từng hiệu ứng. Các hàm chung đã đọc công tắc tương ứng. Với mã riêng hoặc GPU, dùng `videoart.gain("wind")`, `gain("reeds")`, `gain("clouds")`, `gain("steam")`, `gain("matsynth")` và `gain("synth6k")` ở đầu vào tương ứng. Giữ nguyên diễn viên, đồng hồ, máy và màu. Tắt B5 thì dùng lát lặp thường. Tắt Matsynth thì quay về bề mặt phẳng. Khi chuẩn bị sẵn nhiều bản vân, chọn bản theo công tắc lúc vẽ, không lưu trạng thái công tắc vào bộ nhớ đệm.

Tạo lại Doi-chieu.html qua inspection.py rồi chạy preflight.py theo từng mức. Kể cả khi dùng bộ dựng riêng, dùng cùng hàm frame của scene.py qua render.py. Trước khi nén, bộ dựng kiểm tra vai bằng pose_input và tự so bật, tắt từng lớp với hai mốc trong vùng đã khai. Ba số trong `effects` của mỗi tệp `*.render.json` lần lượt đếm điểm ảnh thay đổi ở mốc đầu, mốc sau và điểm có chênh lệch thay đổi theo thời gian. Các số chỉ xác nhận có tác động trong vùng. Chúng không xác minh nguồn tài nguyên, nguyên nhân của từng điểm ảnh hoặc độ tự nhiên. Ghi nguồn bản đồ, công thức, hạt giống, mã băm và bản đối chứng trong hồ sơ. Khai đủ tệp và shader trong dependencies.

Trước khi duyệt, xem bản nén ở 1× và vùng cắt đã trừ máy. Đối chiếu với nguồn và bản nghi ngờ lỗi. Kiểm độc lập xem đồng hồ, vùng tĩnh và các lý do bỏ qua có hợp lý. Khi một lớp bị bỏ quên, sửa đoạn đó và kiểm lại. Không thay kế hoạch thành bỏ qua chỉ để hết báo lỗi.

## Tiếp tục tác vụ dài

Chạy `python S/scripts/techniques.py P` khi mở lại dự án, sau đổi nguồn và trước khi bàn giao. Đọc dòng Next, xem lại tệp liên quan rồi tự tiếp tục ngay ở bước còn thiếu. Chỉ tạo tên đầu ra mới khi cần dựng lại. Sau thay đổi đầu vào, bộ kiểm tra yêu cầu duyệt lại các bước phụ thuộc. Tệp cũ không thay thế cho duyệt mới. Nếu cần chờ người dùng theo Director, giữ đúng điểm dừng. Bản cuối vẫn cần Video Understanding, kiểm âm thanh, Screen.json và review_gate.py. Báo ngắn gọn phần thực dùng, phần đã thử rồi bỏ và giới hạn còn lại.

Bảng được kiểm bắt buộc ở phương án B, phim từ hai góc hoặc từ 15 giây, kể cả khi người dùng chỉ nói “dựng luôn”. Tạo bảng cho mọi phim mới. Phim Workflow 3 cũ một góc ngắn hơn 15 giây chưa chọn B vẫn đọc được khi thiếu bảng. Khi mở lại dự án cũ để dựng bản khác, làm trong phiên bản mới rồi tạo bảng. Không sửa bản đã chốt.

## Kinh nghiệm đã kiểm ở Chân Trời V2

Mảng trắng trên cốc do giữ hơi cũ trong lớp người. Lấy lại màu gốc ở vành ly và kiểm 86 khung với hai nguồn hơi riêng. Đổi từ dịch một vùng cỏ sang 47 bông trước đèo và 49 bông trên đồi, mỗi bông có quán tính riêng. So V1 sau khi trừ máy, vùng mây ở cây táo mèo trôi ngang nhanh hơn khoảng 23–24%, vùng giữa thung ở cảnh cuối khoảng 29%, phần thác tràn gần như giữ nguyên. Đây là số đo cục bộ của bản chốt. Đặt lại tốc độ, kích thước, tọa độ, lực và độ trễ theo từng bộ ảnh. Phim đã dùng các lớp diễn có sẵn. Thử GNM riêng không biến phim này thành phim dựng bằng GNM.
