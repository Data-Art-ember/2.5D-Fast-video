# Apple M2 GPU measurements / Kết quả đo trên Apple M2

[Ruộng bậc thang · Rice Terraces V4](rice.csv) · [Sơn Đoòng V6](cave.csv)

One warmed render worker, 1920 × 1280, 60 fps. Each row records one frame before encoding. Sample 0 starts at 7.00 s for rice and 12.05 s for the cave. Add sample / 60 seconds. Variants rotated order each frame. The two jobs partly overlapped. These samples used scene-specific prototypes before generalization. Full source projects are separate from this distribution.

Một tiến trình dựng cho mỗi cảnh, đo sau khi khởi động. Mỗi dòng là một khung trước khi nén. Lấy số thứ tự chia 60 rồi cộng 7 giây cho ruộng hoặc 12,05 giây cho hang. Các phiên bản đổi thứ tự sau mỗi khung. Hai bài chạy trùng thời gian một phần. Dữ liệu lấy từ bản thử theo từng cảnh trước khi đóng gói thành thư viện.

| Mean ms/frame · Trung bình mỗi khung | CPU | GLSL lighting only | All tested GPU passes |
|---|---:|---:|---:|
| Rice | 73.62 | — | 55.37 |
| Cave | 277.79 | 265.61 | 259.46 |

Separate pass tests, 30 calls each after warm-up. Fixed light fields and precomputed camera offsets. Ratios use unrounded times.

Đo riêng 30 lần mỗi bước. Giữ cố định trường sáng và dùng tọa độ máy quay đã tính sẵn. Tỷ lệ tính trước khi làm tròn.

| Pass · Công đoạn | CPU ms | GPU ms | Speedup |
|---|---:|---:|---:|
| GLSL light compositing · Ghép ánh sáng | 16.82159 | 3.28968 | 5.11× |
| Instanced rice strokes · Vẽ lúa | 23.76539 | 6.11907 | 3.88× |
| Depth mesh sampling · Chiếu ảnh | 12.79369 | 8.03322 | 1.59× |

## MP4

Two warmed runs per variant, 18 frames each, alternating CPU → GPU → GPU → CPU. Generalized modules, raw RGB to FFmpeg, H.264 veryfast, no audio. Start at 7.84 s for rice (CRF 16), 13.48 s for the cave (CRF 14).

Mỗi bản xuất hai lần, 18 khung mỗi lần, không tiếng. Dùng thư viện đã khái quát hóa. Đây là đoạn thử ngắn, chưa đo toàn phim.

| Seconds · Giây | CPU 1 | GPU 1 | GPU 2 | CPU 2 | Mean reduction · Giảm |
|---|---:|---:|---:|---:|---:|
| Rice | 1.597318 | 1.167916 | 1.159765 | 1.569292 | 26.5% |
| Cave | 5.862460 | 5.321131 | 5.285840 | 5.607479 | 7.5% |

Mean absolute channel error compares the final GPU variant with CPU over all RGB values (0–255) before encoding. Rice averaged 0.797 and cave 0.019. Static areas dilute local differences. These figures measure fidelity to the reference, not motion quality.

Sai lệch tuyệt đối trung bình trên thang 0–255 là 0,797 ở ruộng và 0,019 ở hang. Vùng tĩnh làm giảm sai lệch trung bình. Chỉ số này chưa cho biết chuyển động có tự nhiên hơn hay không.
