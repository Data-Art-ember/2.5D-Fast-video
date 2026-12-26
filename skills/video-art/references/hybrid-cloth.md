# Giữ trang phục khi đổi chuyển động

Ở cảnh hành lang Huế, người xem chọn màu, đường viền và nếp áo V9. V10 dựng khối 3D, V11 đưa màu tranh lên khối nhưng dáng áo vẫn thay đổi. V12 giữ các mảnh tranh và dùng khớp 3D điều khiển tay, hông và đèn. V13 thay riêng nhịp lắc gấu đặt sẵn bằng lưới 14 × 15 ghim ở hông, có trọng lực, quán tính, ràng buộc chiều dài và tiếp xúc gần đúng với hai chân. Đây là lựa chọn cho góc sau. Với cảnh xa ít điểm ảnh dùng cloth.panel nếu cần. Với góc xoay lớn cần nhiều góc vẽ hoặc mô hình đầy đủ.

## Dựng

Chuỗi GNM sau retarget có Z hướng về máy. Nếu chưa đổi chiều, truyền z_toward_camera=True cho back_panel. Nếu đã đổi sang Z xa máy, giữ mặc định. Không đảo hai lần. Không áp mô phỏng lên tà đã chuyển động trong clip.

Đo tỷ lệ cơ thể. Dùng khớp GNM đã giải từ MoCap nếu có, kiểm tra thứ tự và hệ trục. Chuyển về mét, trục Y lên, Z xa máy, gốc sàn, loại dịch chuyển toàn cảnh, giữ dao động hông. Đầu vào là chuỗi khớp 3D, không đưa trực tiếp điểm MediaPipe 2D hoặc các kênh nhịp bước. Nếu thiếu dữ liệu, ghi rõ dùng chuyển động thủ công. Tách mảnh tay, thân, đèn. Dùng sleeve_map cho từng đoạn tay có chồng mép, giữ cùng điểm nắm cho quai, ánh đèn và bóng.

```python
from videoart import back_panel, hem_offsets
import cv2
# xyz có dạng (số khung, số khớp, 3). Ví dụ chỉ số từ bản Huế.
cache = back_panel(xyz, fps=24, legs=(56,57,58,60,61,62), pixels_per_m=66)
# u,v là bản đồ ngược từ khung hình về mảnh áo, đã tính hông một lần.
# height tính từ chân theo tỷ lệ chiều cao nhân vật.
dx,dy = hem_offsets(cache[i], u, height, center=83, half_widths=(11,23))
rgba = cv2.remap(sprite, (u-dx).astype('f'), (v-dy).astype('f'), cv2.INTER_LINEAR)
```

Đo lại tâm, nửa rộng đầu và cuối tà, tỷ lệ điểm ảnh theo mét trong ảnh nguồn và ma trận chiếu cho từng cảnh. Không cộng thêm nhịp lắc gấu cũ. Chạy trước một đoạn để vải ổn định, lưu kết quả theo khung để tua. Ghép bóng sau khi biến dạng. Không xử lý tự va chạm, tà trước, ngồi hoặc quay ngang.

## Kiểm tra
So với enabled=False cùng nhịp và góc máy. Xem 1× và phóng gấu khi đổi trụ, tìm chân xuyên vải, đường viền đứt, nếp nhảy, trượt chân, vai và quai đèn rời nhau. Không dùng độ ổn định tâm đèn để đánh giá vải. Đây là mô phỏng 3D chiếu lên tranh 2.5D, không phải bộ dựng toàn bộ trang phục.
