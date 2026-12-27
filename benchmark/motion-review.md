# Tà Xùa & Fansipan · kiểm lại các cảnh đã sửa

[English](#english) · [Quy trình](../skills/video-art/references/motion-control.md) · [Thử nghiệm có kiểm soát](../skills/video-art/tests/test_motion_proof.py) · [Kiểm thử ngân sách và chọn phương án](../skills/video-art/tests/test_work_plan.py)

Dùng các bản phim và lớp tách còn lưu trên máy để kiểm tra khả năng tìm lại lỗi cũ. Agent chọn trước các vùng dễ sai dựa trên lịch sử dựng, hiệu chỉnh các mốc đo theo góc máy rồi chạy cùng cấu hình ở Auto và Director. Mỗi chế độ có 31 phép đo, gồm 22 kết quả trong ngưỡng, 7 cảnh báo và 2 vùng thiếu bằng chứng. Một lỗi có thể tạo nhiều cảnh báo. Đây là kiểm thử hồi quy trên những đoạn đã biết.

| Cảnh | Kết quả đo |
|---|---|
| Hai ly ở Tà Xùa | Lớp tách của bản cũ có phần thừa phía trên cả hai miệng ly. Ở vùng bên trái còn thiếu một phần độ phủ. Cả ba cảnh báo hết ở Chân Trời V2. Phim nén cũng cho thấy mảng sáng lớn phía trên ly bên phải ở bản cũ. Độ tự nhiên của hơi cần xem riêng. |
| Lối đất cạnh lau | Phần biến dạng còn lại sau khi bù chuyển động chung giảm từ 1,64 xuống 0,72 px/s. Ngưỡng thử cho lối đất này là 1 px/s. |
| Thác mây | Đo trên hai nửa của đoạn đối chiếu đã căn máy. Tốc độ cục bộ giảm từ 38,86 xuống 5,64 px/s. Đây là trung vị qua các cặp hình của phân vị 90 trong vùng, quy về chiều cao 1080. |
| Cây táo mèo và đoạn kết | Sau khi bù đường máy, cả hai bản cùng đúng hướng. Mây ở V2 trôi nhanh hơn một chút. Tốc độ mong muốn là quyết định nghệ thuật. |
| Cầu Fansipan | Trong cửa sổ gần 4 giây, điểm thay đổi hình dáng thân sau khi bù dịch chuyển là 0,058 ở Hybrid V2 và 0,123 ở V3. Mốc 0,075 đã hiệu chỉnh cho góc này. Cả hai lần đo chân đều thiếu điểm bám do tà áo che. |
| Nền sân và cổ tay | Nền sân nằm trong ngưỡng ở V2 và V3. So 69 hình ở tay áo trái V3 với V2 sau khi bù 3 giây mở đầu. Sai lệch ở vùng đo nằm trong ngưỡng. Không còn đủ chuỗi Hybrid đầu để đo lại lỗi cũ ở hai cảnh này. |

Bài riêng dùng hai bộ vân tổng hợp khác nhau, mỗi bộ có chuyển động đúng, ngược, rơi sai hướng, nhanh gấp ba và đứng yên. Trên cùng đầu vào không mất dữ liệu, phép thử bật tắt hiệu ứng đơn lẻ phân loại đúng 2/5. Phép thử mới phân loại đúng 5/5 trên cả hai bộ. Kết quả này chỉ mô tả phép thử có kiểm soát.

Quy trình duyệt được kiểm bằng dự án thử có xuất MP4. Cả hai chế độ dừng nếu hướng sai. Director còn chờ duyệt phương án và duyệt chuyển động. Không tái duyệt phim đã phát hành. OR-Tools chia số khung dự kiến cho hai hàng đợi chuẩn bị thành 489 và 495 ở Tà Xùa, 426 và 414 ở Fansipan 35 giây. Chưa đo mức tăng tốc khi dựng toàn phim.

## English

This regression replay used existing local films, a stabilized side-by-side crop and the combined foreground masks. The windows and thresholds were calibrated on known shots. Each mode produced 22 in-range measurements, seven warnings and two inconclusive foot measurements across 31 checks. Several checks can describe one visual issue. No personal source files are included here.

Both modes flagged excess foreground above both cups, a gap in one rim, a bright patch in the encoded coffee shot, path deformation, fast cloud motion and limited torso variation on the bridge. The revised shots cleared those particular warnings. The robe obscures foot contact in both bridge versions. The first Hybrid encode was unavailable for a temporal comparison of the courtyard and sleeve. Tests of the two later versions only establish consistency in the sampled regions. Naturalness still requires playback.

Two synthetic lossless texture sets exercised the same five known motions. The previous on/off probe alone classified two correctly. Direction and speed checks classified all five correctly on both sets. These are controlled examples. They do not estimate accuracy on new films. The test suite also encodes short clips to verify that the two Director approval gates remain in force. The two-worker planning estimates are counts of frames, with no claim of elapsed render time savings.
