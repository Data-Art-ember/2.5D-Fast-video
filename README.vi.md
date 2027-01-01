# 2.5D-Fast-video

[Hướng dẫn sử dụng Video Art · Sơ đồ từ tranh đến phim và ví dụ V10](skills/video-art/HDSD.md)

[English](README.md) · [**Khám phá thư viện phim**](https://data-art-ember.github.io/2.5D-Fast-video/?lang=vi#gallery) · [Tải skill](https://raw.githubusercontent.com/Data-Art-ember/2.5D-Fast-video/main/docs/video-art.zip)

Dựng phim phong cảnh từ ảnh hoặc vẽ hoạt hình từ một câu chuyện. [Thử tám kiểu vẽ Pencil](https://data-art-ember.github.io/2.5D-Fast-video/?lang=vi#pencil) rồi xem [Bơi giữa trời](https://data-art-ember.github.io/2.5D-Fast-video/films/boi-giua-troi.html?lang=vi) và [Đường về mùa hè](https://data-art-ember.github.io/2.5D-Fast-video/films/duong-ve-mua-he.html?lang=vi).

| [![Tà Xùa](docs/stills/ta-xua.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/ta-xua.html?lang=vi) | [![Hội An](docs/stills/hoi-an.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/hoi-an.html?lang=vi) | [![Bơi giữa trời](docs/stills/boi-giua-troi.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/boi-giua-troi.html?lang=vi) | [![Bảy lăng Huế](docs/stills/tombs.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/tombs.html?lang=vi) |
|:--:|:--:|:--:|:--:|
| [Tà Xùa](https://data-art-ember.github.io/2.5D-Fast-video/films/ta-xua.html?lang=vi) | [Hội An](https://data-art-ember.github.io/2.5D-Fast-video/films/hoi-an.html?lang=vi) | [Bơi giữa trời](https://data-art-ember.github.io/2.5D-Fast-video/films/boi-giua-troi.html?lang=vi) | [Bảy lăng Huế](https://data-art-ember.github.io/2.5D-Fast-video/films/tombs.html?lang=vi) |

[Quy trình](https://data-art-ember.github.io/2.5D-Fast-video/?lang=vi#workflow) · [Kỹ thuật](https://data-art-ember.github.io/2.5D-Fast-video/?lang=vi#techniques) · [Cài đặt](https://data-art-ember.github.io/2.5D-Fast-video/?lang=vi#install)

[Thử kịch bản tương tác](https://data-art-ember.github.io/2.5D-Fast-video/?lang=vi#storyboards). Kéo mũi tên trên cầu đá rồi mở từng cảnh trong [Fansipan](https://data-art-ember.github.io/2.5D-Fast-video/films/fansipan.html?lang=vi#storyboard) hoặc [Tà Xùa](https://data-art-ember.github.io/2.5D-Fast-video/films/ta-xua.html?lang=vi#storyboard). Bạn có thể tải bản chỉnh dưới dạng JSON để gửi lại cho trợ lý. Phim đã đăng vẫn giữ nguyên.

**[Phương án B cho phim phong cảnh](skills/video-art/references/composite-b.md)** dựng cảnh lai bằng code từ ảnh. Nền xa dùng các lớp 2,5D. Chi tiết gần dùng khối 3D khi cần đổi góc, đổ bóng hoặc che khuất. Chỉ người nhìn rõ và có chuyển động mới dùng phần hình đã tách từ Flow. Ưu tiên clip đã có. Người xa dùng GNM hoặc code, người tĩnh giữ trong ảnh. [Vật liệu Matsynth và khối 3D](skills/video-art/references/matsynth.md).

[Ghép và kiểm theo vùng](skills/video-art/references/compositing.md) dùng lại lớp diễn, phục hồi nền từng bị che và giữ nguyên phần ngoài vùng sửa trước khi nén. Bộ lập lịch tính cả phần việc tăng thêm. Skill dò viền và đo sai khác ngoài vùng sửa trên clip thử và MP4 cuối.

[OR-Tools](skills/video-art/references/planning-and-regression.md) so các phương án đã xem ở tốc độ thật. Trong mức tài nguyên cho phép, bộ lập lịch ưu tiên độ chân thực và độ mượt trước chi phí và thời gian. Với vai chính diễn phức tạp, xem [Flow phông trơn V10](skills/video-art/references/flow-v10.md). Với cờ vải, khói nhang, lửa và nước chảy, thử [Physika trên máy](skills/video-art/references/physika.md).

**[Auto · Chân Trời V2](skills/video-art/references/ta-xua.md)** cho phép giao một lần để agent tự dựng và kiểm tra phim. Mỗi góc được xét riêng về gió, cỏ lau, mây, hơi nóng, vật liệu Matsynth và chống lặp Synth-6K B5. Mỗi vai được xét nguồn diễn, mẫu có sẵn, MoCap và GNM. Trước khi nén, bộ dựng bật và tắt từng hiệu ứng đã chọn để kiểm tra vùng ảnh có thay đổi. Agent vẫn cần xem lại chuyển động và ghi lý do loại các kỹ thuật không phù hợp.

**[Kiểm chuyển động ngay trên phim](skills/video-art/references/motion-control.md)** · Auto và Director cùng đối chiếu hướng mây, độ vững của đường đá, chuyển động của nhân vật và viền ghép. Mở dải hình ở mốc cần sửa từ trang đối chiếu. Khi còn thiếu bằng chứng, agent kiểm tra lại trước khi đi tiếp. Director giữ hai lần bạn duyệt. [Xem cách chia việc với OR-Tools và kiểm lại lỗi cũ](skills/video-art/references/planning-and-regression.md). [Kết quả thử lại trên Tà Xùa và Fansipan](benchmark/motion-review.md).

Khi đã có bảng kiểm kê và MotionPlan.json, agent chạy `python skills/video-art/scripts/techniques.py PROJECT --init` một lần, tự điền Techniques.json rồi tạo lại trang đối chiếu. Bỏ `--init` khi muốn tìm bước cần làm tiếp. Muốn dựng lại dự án cũ dùng phương án B, nhiều góc hoặc từ 15 giây, tạo phiên bản mới có bảng kỹ thuật. Phim đã xuất vẫn giữ nguyên. Với phim có nhiều cảnh hoặc dài từ 15 giây, agent điền thêm MotionChecks.json.

**[Quy trình sản xuất 3](skills/video-art/references/workflow3.md)** · Auto tự xử lý các vòng duyệt trung gian. Director chờ bạn duyệt ảnh và chuyển động. Mỗi vật thể có mã riêng, mô tả hành động và nhận xét độc lập. Chọn [nguồn chuyển động](skills/video-art/references/hoi-an-motion.md) cho từng vai. Bước kiểm tra chạy tại máy. Với người nổi bật có chuyển động và thiếu mẫu phù hợp, agent có thể thao tác [Google Flow bằng Computer Use](skills/video-art/references/google-flow.md). Thử một video có sáu ô diễn cùng lúc. Kiểm từng ô rồi ghép hình hoặc đo chuyển động để dựng lại. Bố cục chia ô còn cần thử nghiệm. Chỉ dùng --legacy cho dự án cũ.

**[Giữ cảnh và thay chuyển động nhân vật](skills/video-art/references/fansipan.md)** · Khóa máy và nền đã duyệt, ổn định mặt nạ theo chuyển động, khử màu viền và đặt lại vật che phía trước. Có công cụ lấy mặt nạ bằng Apple Vision trên macOS. Bạn cũng có thể dùng mặt nạ sẵn có.

[![Cầu Vàng, một nửa là phim, một nửa là bản nháp](docs/media/cover.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/?lang=vi)

**Bạn đã có một bức ảnh đẹp. Tại sao phải dựng lại cả thế giới trong đó?**

Bạn gửi ảnh và mô tả cảnh muốn xem. Video-art hướng dẫn trợ lý AI tự viết [kế hoạch 12 tầng](skills/video-art/references/prompt-studio.md) trong `Prompt.md`, chọn công cụ chuyển động rồi dựng phim 2.5D bằng Python. Bạn nhận cả MP4 và mã nguồn để có thể chỉnh tốc độ mây mà vẫn giữ nguyên bước chân trên cầu.

**Có ảnh, bạn có thể bắt đầu ngay. Chỉ có ý tưởng, bạn có thể xem tranh từng cảnh trước.** Chọn cảnh xa, đêm tuyết hoặc cận cảnh. Agent ghi rõ từng người và vật sẽ chuyển động thế nào rồi đối chiếu với phim đã xuất. [Chọn bố cục và chất liệu](skills/video-art/references/art-modes.md) · [Năm mẫu tham chiếu](skills/video-art/assets/motion/README.md) · [Bài học từ sáu cảnh](skills/video-art/references/poetry.md)

**Làm sao để nâng đèn mà bước chân vẫn đều?** [Dưới mưa thành Huế V1–V8](skills/video-art/references/hue.md) tách nhịp tay khỏi nhịp chân. Skill có [13 khung hình minh họa](skills/video-art/references/gallery.md), ba mẫu chuyển động đã xử lý bằng GNM Body và bước kiểm tra nhịp đi trước khi dựng phim. Chỉ cần cài MediaPipe và GNM khi trích động tác mới.

| **24,8%** | **6,6%** | **5,11×** |
|---|---|---|
| Giảm thời gian mỗi khung ở Ruộng bậc thang | Giảm thời gian mỗi khung ở Sơn Đoòng | Tăng tốc riêng bước ghép ánh sáng |

[Đo trên GPU Apple M2](#gpu) · 180 khung mỗi cảnh · Trước khi nén video

[Xem số đo trước và sau tối ưu](#results) · [Khám phá từng lớp chuyển động](https://data-art-ember.github.io/2.5D-Fast-video/?lang=vi#layers)

Trong hình trên, bên trái là phim, bên phải là sơ đồ. Màu trắng đánh dấu phần cố định, màu vàng là chi tiết chuyển động, màu xanh chỉ hướng gió.

## Pencil · Một cảnh, tám nét vẽ

| [![Bơi giữa trời · Hội An](docs/stills/boi-giua-troi.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/boi-giua-troi.html?lang=vi) | [![Đường về mùa hè · Pencil 8A](docs/stills/duong-ve-mua-he.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/duong-ve-mua-he.html?lang=vi) |
|:--|:--|
| **[Bơi giữa trời · 52 giây](https://data-art-ember.github.io/2.5D-Fast-video/films/boi-giua-troi.html?lang=vi)** | **[Đường về mùa hè · 45 giây](https://data-art-ember.github.io/2.5D-Fast-video/films/duong-ve-mua-he.html?lang=vi)** |
| Một con cá đỏ bơi khỏi trang giấy. Theo chân cô gái qua phố Hội, kéo qua 30 khung hình khi cá quay đầu và so cú vồ của mèo ở hai bản dựng. | Toa cuối vừa khuất, cô gái quay vào hẻm rồi chạy ra bờ sông. Bật sơ đồ khớp, kéo qua 36 tư thế và xem chậm cái vẫy tay. |

[Chọn kiểu vẽ và sao chép lệnh](https://data-art-ember.github.io/2.5D-Fast-video/?lang=vi#pencil) · [15 ảnh tham khảo](skills/video-art/references/pencil_art_direction_lookdev.md) · [Mã Bơi giữa trời](skills/video-art/assets/sky/) · [Mã Đường về mùa hè](skills/video-art/assets/pencil/hybrid/)

**[Pencil Hybrid](skills/video-art/references/pencil-hybrid.md) là mặc định trong Auto và Director.** Bạn chọn một trong tám nét vẽ hoặc giao trợ lý chọn. Trợ lý dùng lại tranh bạn đã duyệt. Nếu thiếu nền, nhân vật hay đạo cụ, trợ lý ưu tiên tạo ảnh bằng Codex và dùng Google Flow Images dự phòng. Mã điều khiển từng bước chân, tóc và tà áo ở 48 khung hình mỗi giây. Bạn có thể dựng từ đầu ngay trong video-art.

Auto tự kiểm tra từng bước. Với Director, bạn duyệt tranh và đường đi trước, rồi duyệt chuyển động. Chọn **Pure Code** khi muốn vẽ toàn bộ bằng mã, hoặc **Sprite** khi có bảng tư thế. [Xem cách chuẩn bị tranh và kiểm tra chuyển động](skills/video-art/references/pencil.md)

> $video-art Director · Pencil 1B. Dựng 15 giây cô gái chạy bên bờ sông. Giữ chân bám mặt đường, cho tóc và cỏ lau bay cùng chiều gió.

## Cầu Vàng

![Tám khoảnh khắc của một bước đi, khung dây và người phụ nữ áo dài đỏ hoàn thiện](docs/drawings/bridge-stride.webp)

Bốn người mặc áo dài thong thả đi giữa trời. Bàn chân đang trụ không được trượt. Tà áo là tấm lưới nhiều ô nhỏ, tóc bay theo từng lọn, còn trong rừng, cụm lá nào có gốc của cụm đó. Khoảng giây thứ tám, một cơn gió đi ngang qua tất cả, gặp ai người đó mới lay động. [Xem chuyển động](https://data-art-ember.github.io/2.5D-Fast-video/films/bridge.html?lang=vi).

## Hồ Gươm

![Một chiếc lá chao xuống mặt nước](docs/drawings/lake-leaf.webp)

Cái cây đâu phải tờ giấy, nên mã phải đi tìm xương của nó, từng khớp một. Vài chiếc lá rời cành, chạm nước ở đâu thì vòng sóng mở ra ở đó. Phía sau có chiếc ghe nhỏ đi ngang, đo cỡ theo Tháp Rùa. [Xem chuyển động](https://data-art-ember.github.io/2.5D-Fast-video/films/lake.html?lang=vi).

## Hang Sơn Đoòng

![Đường bay của 24 con én, con đầu đàn màu trắng](docs/drawings/cave-swallows.webp)

Một người nhỏ xíu giơ hai tay đón nắng giữa làn hơi nước. Máy quay đi theo ánh sáng, bay ra khỏi hang, và ngoài đó đàn én đang nhìn theo con đầu đàn mà lượn. [Xem chuyển động](https://data-art-ember.github.io/2.5D-Fast-video/films/cave.html?lang=vi).

## Ruộng bậc thang

![Sáu mươi đường, mỗi đường là độ nghiêng của một thân lúa trong hai mươi giây](docs/drawings/rice-lines.webp)

Cả ruộng cùng đón một làn gió, nhưng chẳng có hai thân nào lay động giống hệt nhau. Mỗi đường ở trên là một thân lúa từ đầu tới cuối phim. Hai dải núi chéo là hai cơn gió đang đi qua ruộng. [Xem chuyển động](https://data-art-ember.github.io/2.5D-Fast-video/films/rice.html?lang=vi).

## Tràng An · Hai cánh cò, hai nhịp bay

[![Phim Tràng An và sơ đồ chuyển động](docs/media/trang-an.webp)](https://data-art-ember.github.io/2.5D-Fast-video/films/trang-an.html?lang=vi)

Con cò đi trước vỗ cánh 13 lần. Con sau vỗ 17 lần rồi đáp muộn hơn 1,65 giây. Dưới sông, bàn tay người chèo bám theo cán. Thuyền đi tiếp, vòng sóng vẫn lan từ nơi mái chèo chạm nước.

[Thử thanh kéo](https://data-art-ember.github.io/2.5D-Fast-video/films/trang-an.html?lang=vi) · [Phim có tiếng](docs/media/trang-an.mp4) · [Bài học V1–V5](skills/video-art/references/trang-an.md)

## Việt Nam trong thơ · V6

[![Việt Nam trong thơ](docs/media/poetry.webp)](https://data-art-ember.github.io/2.5D-Fast-video/films/poetry.html?lang=vi)

Sáu tranh, 42 giây. Hai người cấy lúa cúi lệch nhịp, em bé nhún theo lưng trâu, người lái đò kéo mái chèo. Ba sơ đồ minh họa chuyển động từ 214 tư thế cấy lúa đã nhận diện, 94 khung hình cưỡi trâu và 85 mẫu chèo thuyền.

[Xem phim và kéo thanh so sánh](https://data-art-ember.github.io/2.5D-Fast-video/films/poetry.html?lang=vi) · [MP4](docs/media/poetry.mp4) · [Dữ liệu và nguồn](skills/video-art/assets/motion/README.md)

### [Một ngày qua bảy lăng Huế · V12](https://data-art-ember.github.io/2.5D-Fast-video/films/tombs.html?lang=vi)

[![Một ngày qua bảy lăng Huế](docs/media/tombs.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/tombs.html?lang=vi)

Theo chân một cô gái qua bảy lăng trong 60 giây. Kéo thanh chia để xem cô đưa máy lên chụp, du khách bước khác nhịp, nước rơi từ lá liễu và năm bước lên thềm. [MP4](docs/media/tombs.mp4) · [Hướng dẫn chuyển động](skills/video-art/references/seven-tombs.md)

### [Dưới mưa thành Huế · V8](https://data-art-ember.github.io/2.5D-Fast-video/films/hue.html?lang=vi)

[![Dưới mưa thành Huế](docs/media/hue.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/hue.html?lang=vi)

Theo chân hai mẹ con qua sân mưa. Kéo thanh so sánh để xem GNM Body 3D, MoCap, giọt mưa trên cành và bảy cánh đào rơi. [MP4 · 40 s](docs/media/hue.mp4)

## Agent đã xử lý những gì?

| Phim | Chi tiết trong cảnh | Số khung | Số vị trí phải tính, cả phim | Kết xuất ước tính |
|---|---|---:|---:|---:|
| Cầu Vàng | 1.292 cụm lá, 1.792 ô vải áo dài, 84 lọn tóc, 39 cánh hoa, 15 chim | 900 | 1,2 triệu (cụm lá) | 2,6 phút |
| Hồ Gươm | 9.163 đoạn cành, 278 cụm lá, 18 lá rơi, 17 chim, 1 ghe chèo | 1.200 | 11 triệu (đoạn cành) | 6,5 phút |
| Hang Sơn Đoòng | 1.250 hạt hơi nước, 24 con én, 6 giọt nước, 1 người | 1.200 | 1,5 triệu (hạt nước) | 3,1 phút |
| Ruộng bậc thang | 4.200 thân lúa, 11 tán cây, 3 người, 2 đợt gió | 1.200 | 5 triệu (thân lúa) | 2,7 phút |
| Tràng An V5 | 24 thuyền trên tuyến, 2 con cò, 12 chim xa | 450 | 10.800 (vị trí thuyền, gồm cả ngoài khung) | Chưa đo |

Số vị trí là số chi tiết nhân số khung hình.

<a id="gpu"></a>

## Vẽ 4.200 thân lúa trong 6,12 mili giây

Gió vẫn tác động lên từng thân lúa theo nhịp riêng. GPU vẽ nhiều đoạn thân và lá cùng lúc. Bước này giảm từ 23,77 xuống 6,12 ms. Khi tính cả người đi bộ, khói bếp và phần còn lại của cảnh, thời gian mỗi khung giảm **24,8%**.

| Cảnh | CPU | CPU kết hợp GPU | Thời gian giảm |
|---|---:|---:|---:|
| Ruộng bậc thang V4 | 73,62 ms | 55,37 ms | **24,8%** |
| Sơn Đoòng V6 | 277,79 ms | 259,46 ms | **6,6%** |

Ở Sơn Đoòng, ghép ánh sáng nhanh gấp **5,11 lần** và chiếu ảnh qua lưới chiều sâu nhanh gấp **1,59 lần**. Cả hai chỉ chiếm một phần thời gian dựng phim.

Mỗi đoạn dài 3 giây ở 1920 × 1280, 60 fps. Mép lúa hơi khác do cách làm mịn. Phép đo đánh giá tốc độ, chưa chứng minh chuyển động tự nhiên hơn. Kết quả GPU độc lập với phép đo CPU bên dưới.

[Hướng dẫn GPU tùy chọn](skills/video-art/references/gpu.md) · [Số liệu từng khung và thời gian xuất MP4](benchmark/gpu/)

<a id="results"></a>

## Tối ưu được bao nhiêu khi giữ nguyên từng điểm ảnh?

Trong phim Ruộng bậc thang, 11 tán cây nằm sát nhau. Chỉ tính chuyển động cây trong vùng này giúp máy bớt việc mà vẫn giữ đủ 4.200 thân lúa. Trên Cầu Vàng, tán rừng trải rộng hơn. Bản thử tính trước màu sương, giới hạn vùng phản sáng trên nước và dùng chung phép tính gió cho các lá trên cùng nhánh.

| Phim | Trước → sau (ms/khung) | Giảm thời gian | RAM đỉnh trung bình | Khung RGB trùng khớp |
|---|---:|---:|---:|---:|
| Ruộng bậc thang V4 | 72,11 → 55,24 | **23,4%** | 277,9 → 251,8 MiB | 1.200/1.200 |
| Cầu Vàng V11 | 124,99 → 120,25 | **3,8%** | 273,5 → 283,6 MiB | 900/900 |

Mỗi phim đo 3 lượt sau khi khởi động, mỗi lượt 70 khung cho ruộng lúa và 50 cho cầu. Phép đo chỉ tính thời gian tạo dữ liệu RGB. RAM đỉnh giảm **9,4%** ở ruộng lúa và tăng **10,1 MiB** ở Cầu Vàng. Khi kiểm tra riêng toàn bộ hai phim, dữ liệu từng khung trước khi nén đều khớp với bản gốc.

**Riêng bước vẽ khói nhanh gấp 8,6 lần.** Ở 1920 × 1080, [smoke.py](skills/video-art/scripts/videoart/smoke.py) chỉ xử lý vùng chứa khói và phần viền mờ. Thời gian trung bình giảm từ **39,90 xuống 4,64 ms** qua 2 lượt mỗi bản, mỗi lượt 15 lần. Cả 36 trường hợp kiểm tra với các vị trí, kích thước ảnh và thời điểm khác nhau đều cho kết quả trùng khớp.

[Hướng dẫn tối ưu](skills/video-art/references/efficiency.md) kết hợp kỹ thuật khoanh vùng của dự án với một số ý tưởng từ [NVlabs Nano-code2video](https://github.com/NVlabs/nanolize/tree/b184db3dbd47c0a0b7ee6bf2fb9164c314239319/nano-skill/nano-code2video). Agent tính trước phần cố định, dùng lại phép tính trùng và có thể gửi mảng RGB trực tiếp tới FFmpeg khi chạy một tiến trình. Không cần cài Nanolize. Kết quả trên thuộc các bản thử cụ thể và phụ thuộc vào từng cảnh.

## So với Blender

Phép đo riêng này tính cả thời gian ghi từng khung ra ảnh PNG trên máy Apple M2, RAM 16 GB. Thời gian cho 20 giây phim là ước tính từ 1.200 khung.

| Cảnh thử ở 1920 × 1280 | Mỗi khung | Ước tính 20 giây |
|---|---:|---:|
| Video-art · Ruộng bậc thang | 0,135 giây | 2 phút 42 giây |
| Blender EEVEE · 64 mẫu | 3,51 giây | 1 giờ 10 phút |
| Blender Cycles · 128 mẫu | 35,26 giây | 11 giờ 45 phút |

Cảnh thử Blender cũng có 4.200 thân lúa nhưng khác bố cục và độ phức tạp. Chưa tính chuẩn bị cảnh, lập trình, sửa và nén video. Xem [cách đo và giới hạn](benchmark/README.md).

Khi máy quay phải đi vòng quanh vật thể, hoặc cần thấy mặt khuất không có trong ảnh, bạn nên dùng Blender.

## Làm phim đầu tiên

Pencil dùng thêm hai thư viện Node.js là @napi-rs/canvas và sharp. Lệnh dưới cần Node.js. Lúc dựng phim cần thêm [uv](https://docs.astral.sh/uv/) và [FFmpeg](https://ffmpeg.org). Bạn cứ nhờ trợ lý AI cài giúp cũng được.

```sh
npx -y skills@1.11.0 add Data-Art-ember/2.5D-Fast-video -g
```

Trình cài sẽ hỏi bạn đang dùng trợ lý nào. Claude Code, Codex và Antigravity đều được. Mở phiên mới, gửi kèm ảnh rồi thử:

> /video-art Làm giúp mình phim 15 giây từ tấm ảnh này. Có làn gió từ sông thổi vào, rèm cửa bay lên trước, rồi hơi trà của bà mới ngả theo.

Với Codex, bạn gõ `$video-art`. Bạn cũng có thể [tải ZIP](docs/video-art.zip) rồi đặt thư mục `video-art` vào thư mục skill của trợ lý.

## 20 công cụ mô phỏng chuyển động

### Python · 12

| Dùng cho | Tên trong mã |
|---|---|
| Cơn gió đi ngang bức ảnh | `windfield` |
| Cành cây đung đưa từ gốc ra ngọn | `branches` |
| Lá rời cành, chao xuống, nằm phẳng trên nước | `leaves` |
| Sóng lăn tăn và vòng sóng | `water` |
| Ghe có người chèo | `boat` |
| Lúa, cỏ, lau | `grain` |
| Khói | `smoke` |
| Bước chân theo đường đi | `gait` |
| Đàn chim bay theo con đầu đàn | `flock` |
| Máy quay đi vào trong ảnh phẳng | `camera` |
| Tia nắng và độ sáng | `light` |
| Bay qua cửa hang, ô cửa | `portal` |

### WebGL / Three.js · 8

[Hướng dẫn WebGL](skills/video-art/references/webgl.md) · [Cảnh mẫu trên trình duyệt](skills/video-art/assets/webgl/scene.mjs)

| Chuyển động | Cách hoạt động | Mã nguồn |
|---|---|---|
| Đường sông | Thuyền đổi hướng theo từng khúc sông. | [`river.mjs`](skills/video-art/scripts/videoart/webgl/river.mjs) |
| Người chèo | Tay người chèo chuyển động theo cán chèo. | [`rowboat.mjs`](skills/video-art/scripts/videoart/webgl/rowboat.mjs) |
| Góc mái chèo | Mái chèo nghiêng khi nhúng, kéo và nhấc khỏi nước. | [`blade.mjs`](skills/video-art/scripts/videoart/webgl/blade.mjs) |
| Sóng đuôi thuyền | Sóng lan từ điểm mái chèo chạm nước khi thuyền đã đi xa. | [`wake.mjs`](skills/video-art/scripts/videoart/webgl/wake.mjs) |
| Bóng nước | Gợn nước làm bóng phản chiếu trên sông lay động. | [`surface.mjs`](skills/video-art/scripts/videoart/webgl/surface.mjs) |
| Nhịp cánh | Đầu cánh chuyển động trễ hơn vai một nhịp nhỏ. | [`flight.mjs`](skills/video-art/scripts/videoart/webgl/flight.mjs) |
| Cò đáp xuống | Cò giảm tốc rồi thu cánh khi đáp xuống. | [`egret.mjs`](skills/video-art/scripts/videoart/webgl/egret.mjs) |
| Máy quay | Khi máy tiến lên, cảnh gần lướt nhanh hơn núi xa. | [`glide.mjs`](skills/video-art/scripts/videoart/webgl/glide.mjs) |

Kèm hai công cụ: `render.py` vẽ nhiều khung cùng lúc, `check.py` dò khung thiếu, chỗ giật và tiếng lỗi.

Skill còn có [khung viết prompt 12 tầng](skills/video-art/references/prompt-studio.md) và ghi chép qua từng lần sửa của năm phim: thấy lỗi gì, vì sao, sửa thế nào.

## Thử ngay, chưa cần ảnh

Cảnh hồ này được vẽ hoàn toàn bằng mã.

```sh
cd skills/video-art
uv run --with numpy --with opencv-python-headless --with pillow --with scipy --with scikit-image python scripts/render.py assets/lake lake.mp4 --seconds 8 --fps 30 --workers 4
```

## Vài điều nên biết

Skill không kèm công cụ tạo ảnh. Bạn dùng ảnh và nhạc mà mình có quyền dùng nha. Các phim ở đây được mô phỏng từ ảnh tĩnh, không phải cảnh quay thật. Nguồn ảnh nằm trong [NOTICE](NOTICE.md). Mã và phần hướng dẫn dùng [giấy phép MIT](LICENSE).

Nếu bạn làm được phim nào, mở một issue khoe mình xem với. Mình tò mò lắm, không biết trong ảnh của bạn gió thổi ra sao.

Xem thêm [skill vẽ tranh Đông Hồ](https://github.com/Data-Art-ember/dong-ho-folk-art-generator).
