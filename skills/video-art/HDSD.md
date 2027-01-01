# Video Art · Hướng dẫn từ tranh đến phim

**Cách dùng nhanh** — Gửi tranh hoặc mô tả cảnh. Nói rõ điều gì cần chuyển động, điều gì phải giữ yên và bạn muốn duyệt ở đâu. Agent sẽ chọn kỹ thuật theo từng vật thể.

> **Ví dụ có thể dùng ngay**
> $video-art Dựng phim 8 giây từ tranh này. Giữ nét vẽ. Cho ông áo đỏ giơ tay, tà áo bay nhẹ, chân đứng vững trên đá. Máy tiến gần, mây lướt qua tiền cảnh. Ưu tiên chân thực và mượt. Dùng Director. Chỉ dùng tài nguyên trên máy cho đến khi mình cho phép dùng Flow.

**Auto** tự thực hiện các vòng kiểm và sửa. **Director** dừng hai lần để bạn duyệt tranh cùng kế hoạch, sau đó duyệt chuyển động. Cả hai đều tôn trọng giới hạn bạn đặt về nguồn, chi phí và việc gửi ảnh ra ngoài. Bạn chọn bản cuối.

## 1. Sơ đồ toàn bộ quy trình

Đọc từ trên xuống. Ba cột giữa là ba nhóm việc có thể kết hợp. Một cảnh chỉ dùng các lớp cần thiết. Nếu máy không có LibreYOLO, agent vẫn kiểm kê và kiểm phim bằng hình gốc.

```text
                   TRANH GỐC   hoặc   Ý TƯỞNG → TRANH
                                   │
                                   ▼
                  Xem tranh và chia khung thành 9 vùng
                       LibreYOLO26 hỗ trợ nếu có
                                   │
                                   ▼
                Kiểm kê từng vật thể → Kịch bản 12 tầng
                                   │
                                   ▼
            Duyệt tranh, kế hoạch và vai diễn    [Director 1]
                                   │
                                   ▼
          Kiểm lớp có sẵn · Chốt phần được sửa và phần giữ
               Thử đoạn khó ở cỡ xuất, xem ở tốc độ thật
              Đo viền và sai khác nếu có đủ hình đối chiếu
                                   │
                                   ▼
          Lọc bản lỗi → OR-TOOLS xếp việc theo từng cảnh
              Tính cả thời gian, RAM, đĩa và lượt có phí
               Ưu tiên chân thực và mượt trong ngân sách
                                   │
           ┌───────────────────────┼───────────────────────┐
           ▼                       ▼                       ▼
        NHÂN VẬT                 VẬT LÝ              BỀ MẶT & CẢNH

    Dùng lại lớp diễn       Dùng lại mô phỏng        Dùng lại vân
    Google Flow V10         Physika hoặc mã             Matsynth
    MediaPipe → GNM          Gió, cành, lau           Synth-6K B5
    Mẫu động tác NPZ         Vải, khói, lửa        Vân, bóng, ánh hắt
     Pencil Hybrid          Nước, mưa, sương      Mây, núi, kiến trúc
           │                       │                       │
           └───────────────────────┬───────────────────────┘
                                   │
                                   ▼
                    Ghép 2.5D / 3D / Canvas / WebGL
                Máy quay, phối cảnh, che khuất, âm thanh
                  Tối ưu kiểu Nanolize · CPU hoặc GPU
                                   │
                                   ▼
                Sửa cục bộ nếu cần → Phục hồi phần lộ
                   Khóa ngoài vùng sửa trước khi nén
                                   │
                                   ▼
         Bản chuyển động · kiểm điểm bám và nhịp  [Director 2]
                                   │
                                   ▼
                 Bản mỹ thuật → Bản cuối → Xem MP4 ở 1×
                                   │
                                   ▼
             Dò viền ghép · Đo PSNR ngoài vùng sửa nếu có
               Đo chuyển động, so lớp, kiểm hình và tiếng
                  LibreYOLO26 hỗ trợ rà người khi cần
                                   │
                                   ▼
                 Đạt → Bàn giao phim, nguồn và kịch bản
        Chưa đạt → Sửa lớp lỗi và kiểm lại từ bước bị ảnh hưởng
```

**Điểm cần nhớ** — Trong Director, chờ bạn duyệt lần một trước khi tạo clip Flow hoặc lập trình chuyển động. Nếu kết quả thử làm thay đổi đáng kể phương án đã duyệt, trình lại phần thay đổi. Xem [quy trình đầy đủ cho agent](references/workflow3.md).

## 2. Bắt đầu từ đâu?

| Bạn có gì? | Agent sẽ làm gì? | Mở khi cần |
|---|---|---|
| Một hoặc nhiều tranh | Giữ bản gốc, xác định chân trời, nguồn sáng, vùng bị che và phần nền phải vẽ bù. | [Đọc và kiểm kê tranh](references/motion-inventory.md) |
| Một ý tưởng | Chia cảnh, chọn góc, chuẩn bị tranh đánh số, giữ đúng người và đạo cụ khi cắt cảnh. | [Bố cục và câu chuyện](references/visual-story.md) · [Chỉ đạo hình](references/direction.md) |
| Muốn phim vẽ tay | Chọn chất liệu trước. Pencil Hybrid tách nền, lớp nhân vật, khớp, nét, giấy và lớp che. | [Bảng 8 phong cách](references/pencil.md) · [14 bước Pencil Hybrid](references/pencil-hybrid.md) |
| Đã có phim, chỉ cần sửa | Chỉ rõ bản, giây xảy ra lỗi, điều muốn đổi và phần phải giữ. Khóa các lớp đã tốt rồi so cùng mốc. | [Khóa cảnh và thay nhân vật](references/fansipan.md) · [Ghép theo vùng](references/compositing.md) |

**Quy ước hay gặp** — Đầu vào A là ảnh có sẵn, đầu vào B là ý tưởng. [Phương án dựng B](references/composite-b.md) là cách kết hợp lớp ảnh, mã và phần diễn đã tách, dùng được với cả hai loại đầu vào.

Ví dụ yêu cầu ngắn hơn khi muốn để agent tự làm:

> $video-art Auto. Dựng một cảnh chùa cổ trên núi lúc chạng vạng. Khói nhang và cờ phướn cùng hướng gió. Lửa đèn hắt nhẹ lên tay áo. Giữ máy chậm, không thêm nhạc. Nếu thiếu dung lượng, báo mình trước khi tải thêm.

## 3. Chọn đúng kỹ thuật cho từng lớp

### Người, động vật và trang phục

| Tình huống | Cách xử lý và giới hạn |
|---|---|
| Người thấy rõ, động tác phức tạp | Ưu tiên clip được phép có sẵn nếu khớp dáng, góc và ánh sáng. Khi thiếu, dùng [Flow V10](references/flow-v10.md) nếu có quyền. Kiểm kích thước nhân vật ở cuối cú máy. |
| Nhiều vai phụ độc lập | Có thể tạo [một video chia ô](references/google-flow.md), sau đó tách, kiểm và gắn từng vai. Vai tương tác phải giữ đúng nhịp tiếp xúc. |
| Người xa, cần chỉnh dáng hoặc dựng bằng mã | Dùng mẫu đi bộ, [kho chuyển động NPZ](assets/motion/README.md) hoặc [MediaPipe và GNM Body](references/measured-motion.md). MediaPipe đo khớp. GNM dùng dữ liệu khớp để điều khiển cơ thể. NPZ là tệp lưu dữ liệu. |
| Tay cầm ly, chèo thuyền, tà áo | Gắn tay với đạo cụ, kiểm chiều dài tay, bàn chân và vai. [Trang phục](references/hybrid-cloth.md) có thể đi theo khớp. Khi vải đã bay trong clip, tránh mô phỏng thêm trên cùng vùng. |
| Động vật, chim | [Theo dõi điểm trên con vật](scripts/animal_track.py), dùng [dáng bốn chân](scripts/videoart/quadruped.py) hoặc [đàn chim](scripts/videoart/flock.py). Tách đoạn khi bị che. Không áp khung xương người cho con vật. |
| Cần tìm người hoặc kiểm viền | [LibreYOLO26 Large Segmentation](references/flow-v10.md) hỗ trợ khoanh người và tạo mặt nạ. OpenCV xử lý màu nền, mép và độ ổn định giữa các hình. Vẫn phải soi tóc, tay, vạt áo và đạo cụ. |

### Khung cảnh, vật liệu và ánh sáng

| Bạn muốn thấy | Kỹ thuật | Dấu hiệu cần sửa |
|---|---|---|
| Máy tiến vào tranh | **2.5D và thị sai** chia ảnh theo độ sâu. Lớp gần dịch nhiều hơn lớp xa. [Máy quay và phối cảnh](references/library.md) | Lộ lỗ sau cây, mép ảnh bị kéo, chân trượt khỏi đá. |
| Máy vượt cửa, qua hang hoặc đổi góc | Dùng [hình khối 3D](scripts/videoart/projection3d.py), lớp che, vùng mở và [WebGL với Three.js](references/webgl.md). | Tranh một góc thiếu phần sau. Cần dựng hoặc vẽ thêm trước khi quay vòng. |
| Đá, gỗ, tường có độ nổi | [Matsynth](references/matsynth.md) điều khiển hướng bề mặt, độ nhám và cách bắt sáng. | Vân trượt theo máy, mặt đá bóng như nhựa. |
| Mây rộng, mặt lát dài không lộ ô | [Synth-6K B5](references/ta-xua.md) giảm lặp hoa văn. Giữ cùng cách trộn các lớp vật liệu giữa các hình. | Vân nhấp nháy hoặc lặp thành hàng. Gió mới quyết định hướng mây trôi. |
| Đèn lồng chiếu lên người | Dùng chung biến thiên của nguồn lửa cho lõi sáng, quầng sáng, ánh hắt, bóng và lớp nhận sáng. | Đèn bị che nhưng mặt vẫn sáng, cả người cùng chớp. |

### Chuyển động tự nhiên và vật lý

Cùng một cơn gió có thể làm lay ngọn lau, tà áo và khói ở những thời điểm khác nhau. Chọn điểm bám, độ cứng và độ trễ riêng cho mỗi vật.

| Lớp | Cách sẵn có trong thư viện | Khi nên thử thêm |
|---|---|---|
| Cành, lá, lúa, lau | WindField, Branches, FallingLeaf, Grain và Reeds giữ gốc, điều khiển từng phần. | [Hồ Gươm](references/ho-guom.md) · [Mùa vàng](references/mua-vang.md) · [Tà Xùa](references/ta-xua.md) |
| Cờ và vải treo | Cloth uốn tấm vải theo mép được neo. | Physika Cloth khi cần nếp gấp và quán tính rõ. Không tự may áo từ ảnh. |
| Hơi nóng, khói | Steam bám miệng ly, Smoke theo nguồn và gió. | Physika Incense lấy mật độ khí từ mô phỏng cháy gỗ để xấp xỉ khói nhang. |
| Lửa và ánh hắt | Fire điều khiển dao động sáng và tàn lửa. | Physika Lamp khi cần hình lửa và ánh hắt biến thiên cùng nguồn. |
| Hồ, thuyền, nước chảy | Water cho gợn và vòng sóng. Rowboat gắn nhịp chèo với thuyền và vệt nước. | Physika Water cho dòng chảy, bể và vật cản. Mô phỏng ít nhất bằng tốc độ hình đầu ra để tránh lặp khung. |
| Mưa và lá ướt | Điểm va chạm, giọt đọng, giọt rơi và phản ứng của lá. | [Chuyển động qua nhiều cảnh](references/seven-tombs.md) · [Phản chiếu và mặt nước](references/trang-an.md) |

[Physika](references/physika.md) chạy riêng khi đã có môi trường phù hợp. So với cách dựng cục bộ trên cùng đoạn khó. Mỗi lớp dùng nguồn đã chọn và được kiểm bằng cách tắt riêng lớp đó. Nếu bỏ một cách, ghi lý do theo mã vật thể.

## 4. Agent điều phối công việc như thế nào?

**OR-Tools** sắp các việc chuẩn bị theo cảnh. Một phương án có thể gồm nhiều việc nhỏ như tách người, mô phỏng cờ, dựng vân đá và ghép sương. Agent đo và thực hiện từng việc. Bộ lập lịch chỉ chọn trong các phương án đã được đánh giá và nằm trong giới hạn thời gian, RAM, ổ đĩa và lượt có phí.

1. So hai clip riêng của cùng đoạn ở cùng kích thước và tốc độ hình. Xem ở tốc độ thật, rồi soi các khung khó. Người hoặc agent xem clip đánh giá độ chân thực và độ mượt.
2. Bảo vệ tiêu chí yếu nhất của cảnh yếu nhất trước. Ví dụ, trong cùng ngân sách, bản **4/5 chân thực và 4/5 mượt** thắng bản **5/5 và 3/5**.
3. Tối ưu các điểm còn lại. Khi chất lượng ngang nhau, ưu tiên ít lượt phí rồi mới đến thời gian. Nếu chỉ có một cách khả thi, ghi giới hạn. Khi thiếu OR-Tools, lịch dự phòng vẫn phải qua kiểm tra tài nguyên.

Xem [quy tắc chấm và lập lịch](references/planning-and-regression.md). Kết quả tối ưu phụ thuộc dữ liệu đầu vào. Nhãn “tối ưu” không xác nhận rằng phim đã đẹp.

| Khâu | Cách giữ chất lượng |
|---|---|
| Tính và vẽ | [Kỹ thuật từ Nanolize](references/efficiency.md) giúp tính trước phần tĩnh, dùng lại dữ liệu và chỉ xử lý vùng thay đổi. [GPU](references/gpu.md) hỗ trợ ánh sáng, lưới và nhiều nét vẽ. So với bản CPU trước khi chọn. |
| Lớp vẽ tay | [Canvas và Pencil](references/pencil-engine.md) giữ nét, lớp giấy, dáng khớp và vật che. Chỉ ghép hình người từ clip khi có yêu cầu rõ. |
| Âm thanh | [Đồng hồ chung](references/timeline.md) giữ đúng mốc bước chân, tiếng nước, tiếng vật chạm, chuyển cảnh và khoảng im lặng. Chỉ dùng nhạc có quyền sử dụng. |
| Kiểm tra | [Motion Proof](references/motion-control.md) đo hướng, độ trôi, biến dạng, độ phủ và sai khác. Xem thêm từng khung cạnh nhau, chuyển động ở 1×, ánh sáng, âm thanh và nháy một khung. |
| Nâng cấp skill | Phương pháp agent-opt của Agent Lightning so lại ca lỗi và ca sạch trước và sau khi sửa. Kiểm riêng mẫu chưa dùng để điều chỉnh. [Cách kiểm thử](references/planning-and-regression.md) |

### Sửa một phần phim mà vẫn giữ cảnh cũ

Ví dụ anh chàng uống nước ở Tà Xùa. Bạn muốn sửa viền tay và chiếc ly. Nếu đã có đoạn diễn đúng nhịp, agent dùng lại lớp đó. Chỉ vùng cho phép mới được thay đổi.

```text
     PHIM CHUẨN              LỚP DIỄN ĐÃ TÁCH          PHẠM VI SỬA
     Cảnh, camera            Người, tay, ly          Cả bóng và mép cũ
          │                          │                       │
          ▼                          ▼                       │
    Tìm phần nền lộ            Dùng lại chuyển động          │
    ở các hình kề              và độ trong suốt              │
          │                          │                       │
          └─────────────┬────────────┘                       │
                        ▼                                    │
            Ghép lại trên nền sạch ◀─────────────────────────┘
                        │
                        ▼
           Giữ nguyên bên ngoài vùng sửa → Nén MP4
                        │
             ┌──────────┴──────────────────────┐
             ▼                                 ▼
       Dò viền sáng, tối               So màu ngoài vùng sửa
       Quanh tóc, tay, ly              PSNR so với phim chuẩn
             │                                 │
             └──────────┬──────────────────────┘
                        ▼
            Xem mốc nghi ngờ và cả đoạn ở 1×
             Đạt → giao  ·  Chưa đạt → sửa lớp lỗi
```

**Phục hồi nền** lấy màu ở hình kề khi người đã đi qua. Nếu núi, mây hoặc ánh sáng không còn khớp, giữ nền đã chuẩn bị. Cảnh bị che suốt cần vẽ bù. Nếu máy đang di chuyển, căn khớp hình trước khi mượn nền.

**Dò viền** đánh dấu chỗ sáng hoặc tối bất thường. Hãy soi các chi tiết nhỏ trước khi làm mềm. Viền sáng tự nhiên do ngược nắng vẫn có thể bị đánh dấu.

**PSNR ngoài vùng sửa** cho biết màu còn gần phim chuẩn đến đâu sau khi nén. Số dB càng cao thì sai khác càng nhỏ. Nếu có thể, so thêm bản chỉ nén lại. Mức dB cao vẫn có thể đi kèm tay méo hoặc chân trượt trong vùng sửa.

**Khi nào chạy** — Khi có mặt nạ nhân vật, có thể dò viền ngay cả với phim mới. Khi có phim chuẩn và mặt nạ vùng sửa, có thể khóa nền và đo PSNR. OR-Tools nhận các bước phù hợp và chi phí từ [kế hoạch ghép theo cảnh](references/compositing.md). Agent loại bản vượt ngưỡng đã chốt trước khi xếp lịch, rồi kiểm lại phim cuối.

## 5. Ví dụ ông áo đỏ trong tranh núi

```text
                     TRANH GỐC
                         │
          ┌──────────────┴──────────────┐
          ▼                             ▼
     TÁCH ÔNG ÁO ĐỎ                LÀM SẠCH NỀN
     Phóng lớn người               Xóa người và bóng cũ
     Chừa biên tay, áo             Vẽ bù phần bị che
          │                             │
     Flow · máy cố định            Núi xa · mây nhiều tầng
     Phông xanh từ đầu             Tùng · đá · sương gần
          │                             │
     Tách màu và sửa viền           Dịch theo độ sâu
          └──────────────┬──────────────┘
                         ▼
             Neo bàn chân vào mỏm đá
            Khớp màu, ánh hắt và bóng
                         │
                         ▼
          Máy tiến gần · mây đi trước người
                         │
                         ▼
          Dò viền áo, tóc, chân sau khi nén
         So đầu, giữa, cuối và xem trọn đoạn
```

Với [V10](references/flow-v10.md), thử để người cao khoảng 60–65% khung nguồn. Chừa thêm biên về phía tay đưa ra. Nếu áo có màu xanh lá, cân nhắc phông xanh dương. Khi máy tiến gần, lấy mẫu từ clip người còn lớn ở mỗi khung. Chân và đá phải chuyển động cùng nhau. Tà áo nằm trong clip nên muốn đổi riêng phải tách thêm lớp.

**Khi cần sửa** — Nếu tay bị cắt trong clip nguồn, nới khung lúc tạo. Nếu tay chỉ mất sau ghép, kiểm mặt nạ và vật che. Nếu người rõ mà cây đã vỡ nét, giảm mức tiến hoặc chuẩn bị nền độ phân giải cao hơn.

## 6. Mở tệp nào khi quay lại dự án?

Các tệp dưới đây nằm trong **thư mục phim** sau khi agent tạo. ZIP của skill chứa công cụ và tài liệu. Phim riêng, môi trường Python, tài khoản, mô hình AI và bộ nhớ tạm được giữ ngoài ZIP.

| Bạn muốn kiểm tra | Mở tệp |
|---|---|
| Các bước ghép đã chọn, lớp dùng lại và bản thử bị loại | `WorkPlan.json` → `queue` → `composite`. [Cách đọc kết quả](references/compositing.md) |
| Sai khác nền và mốc viền cần xem trên phim cuối | `final.render.json` → `composite.shots`. Mốc hình đếm từ 0 trong từng cảnh đã khai báo. |
| Xem bằng mắt, duyệt từng cảnh và từng vai | **Doi-chieu.html** trong trình duyệt. [Cách xem](references/inspection.md) |
| Xem ý đồ, bố cục và các hành động | ArtDirection.md, Inventory.md và [Prompt.md đủ 12 tầng](references/prompt-studio.md). Tầng 1–5 lo ý đồ và tranh. Tầng 6–10 lo nhịp, máy, vật thể, ánh sáng và âm thanh. Tầng 11–12 lo kiểm và sửa. |
| Xem ai làm gì, ở thời điểm nào | MotionPlan.json. Tầng 8 trong Prompt.md ghi điểm bám, đường đi và cách kiểm cho từng mã. |
| Xem kỹ thuật nào được chọn hoặc bị bỏ | Techniques.json và WorkPlan.json khi có lập lịch. Gắn nhãn mới vẫn giữ gợi ý cũ. Kiểm lý do loại bỏ nếu một vật thể bị thiếu. |
| Tìm nguyên nhân lỗi chuyển động | MotionChecks.json và các trang motion.proof.html, art.proof.html, final.proof.html nếu có. Kiểm chân trượt, gốc cây, hướng mây và mép ghép ở đúng giây. |
| Kiểm phim đã qua duyệt chưa | Các tệp review.json theo giai đoạn, Observed.json và Delivery.json cho đúng bản MP4. Dựng xong chưa có nghĩa là đã duyệt. |

**Tiếp tục một phim cũ** — Gửi thư mục dự án và nói “Đọc kế hoạch hiện có, tìm bước còn thiếu, giữ các lớp đã duyệt”. Agent chạy `python S/scripts/techniques.py P` để xem bước tiếp theo. S là thư mục skill, P là thư mục phim. Chỉ dùng `--init` khi cần tạo bảng mới.

**Khi đã ưng ý** — Nói rõ “Chốt bản …”. Agent [ghi lại bài học](references/after-approval.md). Việc công bố hoặc dọn tệp cần yêu cầu riêng. Khi muốn dựng lại, giữ nguồn, mặt nạ, dữ liệu đã chọn và hồ sơ kiểm tra.

[Quy trình của agent](SKILL.md) · [Thư viện kỹ thuật](references/library.md) · [Kiểm phim và xuất tệp](references/production.md) · [Tìm kỹ thuật mới](references/research.md)
