# Nhịp đi bộ tham chiếu
walk.json lấy từ 12 tư thế [Muybridge, Animal Locomotion, Plate 2, 1887, bản ghép Jjkutch](https://commons.wikimedia.org/wiki/File:Muybridge_human_male_walking_animated.gif). MediaPipe Pose Landmarker Lite nhận 33 điểm mỗi hình. Chỉ giữ độ nâng hông, độ nghiêng vai so với hông và biến thiên chiều cao thân đã trừ trung bình. Không chứa ảnh. Dùng hai kênh đầu trong videoart.mocap.walk_curve(path)(beat,height). Một chu kỳ bằng hai bước. Khóa tiếp xúc chân bằng gait.Walk, thêm tải và phản chiếu theo từng cảnh. Không coi đây là mẫu người gánh thật.
Khi có video được phép dùng, cắt đúng một chu kỳ hai bước góc máy tĩnh, kiểm tra điểm tiếp xúc trước. Chạy python scripts/extract_walk.py cycle.mp4 pose.task new.json trong môi trường MediaPipe. Chỉ lưu thêm mẫu đã đối chiếu với nguồn. Bộ trích xuất chuẩn hóa thời gian, không lấy vận tốc tuyệt đối từ clip. Không dùng cho động vật. Không cần MediaPipe khi dựng từ JSON.

## Việt Nam trong thơ V6
Gọi một lần sau khi thêm scripts vào đường dẫn Python. Dữ liệu chỉ chứa số đo. Có thể dùng không cần MediaPipe. Chỉ cài MediaPipe trong môi trường riêng khi trích thêm mẫu người. Đặt pose.task bên ngoài kho dự án. Xem lại video thật, kiểm tay chân bị che và độ tin cậy, loại điểm bám sai, nội suy lỗ ngắn rồi lọc mượt. Lưu nguồn, nhịp mẫu, đơn vị và giới hạn. Ghi rõ khi chỉ đo một phần.

| Gọi từ videoart | Ý nghĩa |
|---|---|
| reference('walk')(beat,height) | Hai bước mỗi chu kỳ, chiều cao theo pixel. |
| reference('plant')(t) | Hai người, mỗi người góc thân và hai độ lệch tay chuẩn hóa. 15 mẫu/giây, 214 trong 216 mẫu đạt, bù hai điểm. [Pexels 5646602](https://www.pexels.com/video/farmers-planting-rice-crops-in-paddy-field-5646602/) |
| reference('row')(t) | Vai so với hông và tay so với vai, 85 mẫu chuẩn hóa ở 12 mẫu/giây. Người ngồi, chỉ chuyển phần kéo và trả mái khi nhân vật đứng. [Man on rowboat, Editor](https://commons.wikimedia.org/wiki/File:Man_on_rowboat.webm), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), đo và làm mượt bằng MediaPipe và bộ lọc thời gian. |
| reference('ride')(cycle) | Số chu kỳ bước trâu → nghiêng, nhún, cổ chân, đầu trâu. Theo dấu 2D 94 hình người lớn, lọc hai thành phần tuần hoàn. Chỉnh biên độ theo người cưỡi. [Pexels 19757037](https://www.pexels.com/video/a-man-on-a-water-buffalo-is-walking-down-the-road-19757037/) |
| reference('load') | Độ nghiêng trung vị và khoảng biến thiên vai–hông từ ba ảnh mang bình và giỏ [Muybridge 460](https://commons.wikimedia.org/wiki/Category:Draped_woman_carrying_a_jar_on_her_shoulder_and_a_basket_in_her_hand_then_placing_them_on_the_ground). Chỉ chỉnh tư thế, không suy ra nhịp đòn gánh. |

t tính bằng giây. Hai mẫu hữu hạn plant và row giữ giá trị biên khi vượt đoạn. Với cảnh dài, lập nhịp nghỉ và nối ở tư thế tương thích. Không dùng chu kỳ cưỡi để đặt chân trâu. Dùng quadruped.walk và khóa chân theo nền riêng.

## Huế V8 · 14 motion signals per sample

`hue.json` contains centered joint offsets from the Google GNM Body V4 solve. Only motion signals are supplied. No source footage, MediaPipe model, GNM weights or individual body scans. Shoulder tilt and rotation, elbow/wrist depth and hand offsets use partial joint rotations on a neutral body. The child profile preserves timing from the child clip, not child anatomy. The arm-only profile zeros the four leg channels. Fit the silhouette and lock contacts per shot. See [the working example](../../references/hue.md).

Sources on Pexels, indexed by clip ID. Track the first 150 frames every two frames then trim by sample index. The body is solved after trimming.
- [7958757 slow walk](https://www.pexels.com/video/man-walking-slowly-while-looking-at-camera-7958757/) · adult, crop 0–1, samples [3,67).
- [8083081 children](https://www.pexels.com/video/little-girls-walking-together-outdoors-8083081/) · child, crop 0.25–0.615, samples [6,34).
- [3916507 holding a lamp](https://www.pexels.com/video/a-woman-holding-a-night-lamp-outside-of-home-in-the-dark-3916507/) · lamp, crop 0–0.76, 75 samples, arms only.

[Google GNM source](https://github.com/google/GNM/tree/69a73d4e70c0daacdb2af9e71cc8e52260868781) · [MediaPipe Pose](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker).

## Seven tombs · V12
visitor.json contains six paired differences from 64 samples of [Pexels video 7958757](https://www.pexels.com/video/7958757/) processed with MediaPipe and Google GNM Body V4. The depth pairs are 58/62, 57/61, 10/34, 11/35 and 9/33. Shoulder tilt uses vertical 9/33. Combine with walk.json for hip and lean. Only derived signals are included.
