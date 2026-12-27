# Pencil · Thư gửi gió

## Tiếng Việt

Đây là bản thử hoạt hình 2D cho video-art. Chọn Pencil khi bạn muốn nhân vật có nét chì, mảng màu nước và nền giấy ấm. Ví dụ Hội An dài 40 giây, gồm bảy cảnh không lời. Cô gái đi bộ, đuổi theo máy bay giấy, chậm lại, đón nó trên tay rồi vẫy chào.

Dùng lại cách làm kịch bản, kiểm kê từng vật và trang HTML đối chiếu của video-art. Mỗi cảnh cần có mục tiêu rõ ràng. Khi nhân vật dừng, đế giày phải bám cùng một viên gạch. Khi máy bay đáp, nếp gấp dưới cánh phải chạm lòng bàn tay. Dựng thử đoạn khó trước, kiểm lại trên MP4 ở tốc độ thật và xem từng khung quanh điểm chạm.

[Hồ sơ 12 phần](../assets/pencil/direction.md) và [mã nguồn](../assets/pencil/) đi kèm skill. Để chạy ví dụ, dùng các lệnh bên dưới tại thư mục skill. Cần Node.js, FFmpeg có libx264 và thư viện Canvas. Nếu môi trường đã có Canvas, bỏ qua lệnh npm. Dùng môi trường Python của video-art cho bước kiểm tra.

## English

Pencil is an experimental 2D animation option for video-art. This original seven-shot study follows a woman through Hội An as she chases a paper plane, stops to catch it and waves goodbye. The 40-second film is silent. The example draws the characters and scenery from code at 24 fps, with lighter secondary strokes refreshed eight times per second.

Start from the existing storyboard and object inventory. Mark the contact points in each shot. For instance, keep a planted shoe on the same paving stone and let the lower fold settle onto the open palm. Check these moments frame by frame and watch the encoded movie at normal speed. Use the HTML inspection board and retain both approval points for Director projects.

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

**Phạm vi.** Đây là ví dụ có thể sửa bằng mã. Với phim mới, thay hình vẽ, đường diễn, cỡ cảnh và phép đo theo kịch bản. Công cụ kiểm dùng `videoart.stride` và `motion_proof`. Nó đo chuyển động trong vùng và đối chiếu khung mẫu. Việc tay chạm vật tự nhiên đến đâu vẫn cần người xem. Bộ kiểm chính thức của Workflow 3 chưa nhận trực tiếp khớp 2D của Canvas. Giữ bản này ở mức thử nghiệm, tách khỏi lộ trình B mặc định. Không dùng kết quả của ví dụ để ghi duyệt cho phim khác.

**Scope.** The renderer is an editable study. New films require new drawings, choreography, framing and checks. The inspector reuses `videoart.stride` and `motion_proof`. The numerical checks cover contact geometry, the encoded frames and movement in selected areas. They cannot judge the naturalness of the gesture. Workflow 3 does not yet accept this Canvas rig as a production motion source. Keep the study separate from the default B route and its production approvals.
