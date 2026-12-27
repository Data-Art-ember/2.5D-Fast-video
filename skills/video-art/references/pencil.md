# Pencil · video-art

[Tiếng Việt](#tiếng-việt) · [English](#english) · [15 mẫu / 15 studies](pencil_art_direction_lookdev.md) · [Canvas & Workflow 3](pencil-engine.md)

![1–8, đọc từng hàng từ trái qua phải / Read across each row](pencil.jpg)

## Tiếng Việt

**Chọn nét trước khi dựng.** Nếu người dùng chọn Pencil và chưa nêu số, đưa bảng trên hoặc [bảng tương tác](https://data-art-ember.github.io/2.5D-Fast-video/?lang=vi#pencil), hỏi họ thích kiểu nào từ 1 đến 8 rồi chờ trả lời. Làm điều này cả trong Auto. Nếu họ đã chọn, giao toàn quyền hoặc dặn dựng một lượt không hỏi, tiếp tục ngay. Khi tự chọn, giải thích ngắn lý do. Người dùng chỉ cần chọn số. Trợ lý chọn cảnh tham khảo gần nhất.

| Mẫu | Chất liệu | Medium |
| --- | --- | --- |
| 1A, 1B | Chì và màu nước nhạt Nhật Bản | Pencil and wash |
| 2A, 2B | Ký họa phố | Urban sketch |
| 3A, 3B | Chì than | Charcoal |
| 4A, 4B | Chì màu và phấn tiên | Coloured pencil and pastel |
| 5A, 5B | Bút bi trên giấy vở | Ballpoint on ruled paper |
| 6A, 6B | Phấn trắng trên giấy tối | White chalk on dark paper |
| 7A, 7B | Chì đỏ nâu | Sanguine |
| 8A | Chì kim kiến trúc | Architectural mechanical pencil |

A là phố đường tàu, B là bờ sông cỏ lau. Chỉ có 8A. Nếu được yêu cầu 8B, nói rõ việc dùng 8A để tham khảo nét. Giữ bối cảnh được giao. Có thể phối với Viễn cảnh, Đêm tuyết hay Cận hành động. Chỉ đổi chất liệu giữa phim khi câu chuyện cần và người dùng cho phép.

Mở đúng ảnh từ scripts/style.py và đọc phần tương ứng trong sổ mẫu. Ghi vào ArtDirection.md cách ấn bút, tán màu, gạch bóng, độ sần, khoảng trống, ánh sáng và điểm nhấn. Vẽ lại các nét theo chất liệu. Giữ ảnh mẫu ngoài phim trừ khi người dùng yêu cầu đưa vào. Tranh tĩnh hoặc kịch bản thì dừng đúng phạm vi.

Với phim, viết kịch bản theo giây. Nhân vật muốn gì, vướng chuyện gì, chạm vào vật nào, hành động ấy thay đổi kết cục ra sao? Duy trì hướng nhìn, chừa khoảng trống phía trước và nối cảnh theo một cử chỉ hoặc hình dáng. Lên tiếng động cùng nhịp hành động. Tạo một khung đại diện cho mỗi chất liệu. Tiếp tục [Workflow 3](workflow3.md) với kiểm kê, đủ 12 tầng, kế hoạch chuyển động, HTML đối chiếu, kiểm hiệu ứng, phản biện và xem lại bản nén. Director duyệt tranh và phương án trước rồi duyệt chuyển động. Auto tự kiểm các bước giữa.

**[Hybrid](pencil-hybrid.md) là mặc định cho cả Auto và Director.** Mình dùng lại các tranh đã duyệt. Nếu cần thêm tranh, trợ lý tạo ảnh tĩnh bằng Codex trước, rồi mới dùng Google Flow khi cần dự phòng. Mã điều khiển bước đi, điểm chạm và chuyển động phụ ở 48 khung hình mỗi giây. Bạn vẫn có thể chọn Pure Code để vẽ toàn bộ bằng mã hoặc Sprite để dùng bảng tư thế.

Với nhân vật vẽ chì, dùng mã để điều khiển chuyển động. Nếu dùng MoCap hoặc GNM, lấy khớp để vẽ. Không tự ghép hình người từ clip. Tách tóc và vạt áo khỏi khớp. Đặt giờ chạm, phản ứng và nhả cho từng tương tác. Dùng chung nhịp cho gió, bóng, đạo cụ và âm thanh. Neo chân theo mặt đường. Dùng lại các lớp cố định và kiểm tra đoạn khó trước khi xuất dài. Xem hai bên mỗi điểm cắt, ánh mắt, bàn tay, bóng, vân giấy nhấp nháy và dấu tiếng Việt. Giao phim, kịch bản, mã, nguồn và hạn chế. Chỉ đăng khi người dùng yêu cầu.

## English

Show the [interactive samples](https://data-art-ember.github.io/2.5D-Fast-video/?lang=en#pencil) and ask which of the eight media to use when someone chooses Pencil without specifying one. Wait for a choice unless they already named the look, delegated art direction or requested an uninterrupted run. Explain any choice made on their behalf. Select A for the railway street or B for the river study. Only 8A exists, so disclose the substitution for 8B. The medium works alongside any camera distance. A wide Snow Night composition can keep the colours and climate of a summer landscape.

Read the relevant [lookbook entry](pencil_art_direction_lookdev.md), inspect the actual JPEG and follow the [eight drawing recipes](pencil-engine.md). Record pressure, paper, hatching, negative space and light. A palette change alone is insufficient. Keep reference plates out of final frames unless requested. Honour still-only or script-only briefs.

**[Hybrid](pencil-hybrid.md) is the default in Auto and Director.** Reuse approved artwork. For missing stills try Codex image generation first and Google Flow Images as a fallback. Code animates the drawings at 48 fps. Pure Code draws everything in code. Sprite uses reviewed pose sheets.

Plan a goal, obstacle, interaction and payoff. Test a frame for each medium, then the hardest contact. Use the shared inventory, timeline, HTML board, motion checks and reviews. Director keeps both approvals. Use code, measured joints or GNM to draw the performance. Do not paste in filmed actors by default. Check eye lines, feet, cloth, shadows, paper shimmer and both sides of every cut at playback size. Deliver source, script, film and any limitations. Publish only when asked.

## Bơi giữa trời · Swimming in the Sky

[Phim và phân tích](https://data-art-ember.github.io/2.5D-Fast-video/films/boi-giua-troi.html?lang=vi) · [Film and notes](https://data-art-ember.github.io/2.5D-Fast-video/films/boi-giua-troi.html?lang=en) · [Mã / Source](../assets/sky/)

Chất giấy 1B chuyển sang 6A dưới nước. Xem cách cá uốn mình trong swim.cjs và shoal.cjs, bàn chân mèo trong foreleg.cjs, bóng dưới nước trong reflections.cjs. Mã mẫu dùng lại 145 tư thế chân mèo đã tính. Hai lớp vân tường và đá của máy dựng cùng bản nhạc không nằm trong ví dụ. Phim trên web giữ hình và tiếng của bản dựng.

This editable 12-shot study changes from 1B to 6A on the dive. Inspect the tail wave, turn, foreleg reach and moving reflections in assets/sky/src. The example uses saved paw poses and omits the two optional texture maps and soundtrack. The gallery film includes both. Use FILM_LANG=en for the English end title. Run from the skill root and write to a new directory.

    source scripts/env.sh
    node scripts/check.cjs
    node scripts/render.cjs assets/sky/film.cjs frames proof 6 9.48 36 40 44
    node scripts/render.cjs assets/sky/film.cjs film cat.mp4 384 528
    python3 scripts/qc.py cat.mp4 --frames 144 --fps 48

## Thư gửi gió · A letter to the wind

[Hồ sơ 12 phần / Shot plan](../assets/pencil/direction.md) · [Mã / Source](../assets/pencil/)

Ví dụ cũ gồm bảy cảnh ở Hội An. Kiểm chân cô gái khi dừng và nếp gấp máy bay lúc chạm tay. Bộ kiểm riêng của hai phim mẫu chỉ dùng để học và thử ngắn. Với phim mới dùng [bộ kết nối Canvas](pencil-engine.md) để chạy Workflow 3.

The seven-shot Hội An study follows a paper plane. Check the planted shoe and the paper fold landing on the palm. Both legacy examples have their own checks. For new films use the [Canvas adapter](pencil-engine.md) with the full review process.

Run these commands from the skill directory with Node.js, FFmpeg with libx264 and the usual video-art Python environment. Skip the npm step if Canvas already resolves. Use a new output directory for each render.

```sh
S="$PWD"
P="$PWD/pencil-study"
mkdir -p "$P"
cp -R "$S/assets/pencil/." "$P/"
cd "$P"
npm install --no-save --no-package-lock @napi-rs/canvas@0.1.100
node check.cjs
node render.cjs key key
node render.cjs film sample.mp4 27 32
node render.cjs film Thu-gui-gio-Hoi-An.mp4
PYTHONPATH="$S/scripts" python inspect_film.py Thu-gui-gio-Hoi-An.mp4
```

| Phần · Part | Tiếng Việt | English |
| --- | --- | --- |
| `motion.cjs` | Nhịp bước, khớp chân tay, đường bay, mốc cắt | Gait, joint positions, flight path and cuts |
| `figure.cjs`, `face.cjs` | Dáng người, áo dài, ánh mắt và tóc | Figure, fabric, gaze and hair |
| `pho.cjs`, `song.cjs`, `air.cjs` | Phố, bờ sông, đèn, chim và thuyền | Street, riverbank, lanterns, birds and boat |
| `scene.cjs`, `pen.cjs`, `paper.cjs` | Máy quay, nét vẽ và vân giấy | Camera, outlines and paper grain |
| `check.cjs`, `inspect_film.py` | So nhịp bước, vị trí tiếp đất, tám khung mẫu và tám vùng trên phim | Compare cadence, planted feet, eight reference frames and eight regions in the encode |
