# Chọn nguồn chuyển động trước khi dựng người

Đọc [mặc định B cho phim mới](composite-b.md). Các ví dụ toàn khung bên dưới mô tả dự án cũ.

Mỗi vai có một nguồn điều khiển chính cho từng đoạn. Khi chuyển từ khớp sang dùng hình trực tiếp, bỏ track cũ khỏi sources và ghi nó vào source_review nếu còn dùng để đối chiếu. Ghi vào tầng 8 tên tệp, ai trong clip, khoảng khung, hướng đi, chân trụ hoặc tay cầm, phần giữ từ nguồn, phần tự dựng. Nếu khách muốn phim hoàn toàn bằng mã hoặc chỉ dùng ảnh gốc thì không đưa hình từ clip vào phim. Không tự gửi ảnh lên dịch vụ bên ngoài.

Khi thiếu một lần diễn đúng, lọc vai theo mức nhìn rõ trong phim và đọc [tạo nhiều ô cùng lúc bằng Google Flow](google-flow.md). Chọn plate, track hoặc hybrid trước khi tạo. Ảnh từ ô đã tách là nguồn đầu vào cho đúng một trong ba cách.

## Chọn theo hình sẽ xuất hiện

| Tình huống | Cách dựng | Thử trên hình ghép |
|---|---|---|
| Clip được phép dùng có đúng người, trang phục, góc và hành động | `driver: plate`. Giữ hình người, tóc, vải, vật cầm và bóng tiếp xúc trên cùng một đồng hồ. Ưu tiên nhịp gốc. | Chỉ ghép người hoặc nhóm đã tách bằng mặt nạ mềm, có bù máy. Xem viền đầu, tà áo, sàn và bàn chân. |
| Giữ nhân vật trong tranh hoặc đổi góc nhìn | `driver: track`. Dùng mẫu đúng hành động, đo bằng MediaPipe rồi chuyển sang khớp GNM. Với người đi xa có thể dùng visitor. | Kiểm chân trụ và tay đổi bên. Thử riêng mỗi chuỗi khớp. Chuỗi 64 khớp không thay cho vải, tóc, đường đi và bóng tiếp đất. |
| Đạo cụ phải bám vào cảnh, ví dụ chèo, nâng cốc | `driver: hybrid`. Dùng một track, khai `constraints` mô tả phần tự giải. | Khóa điểm nắm và chiều dài, thử `acting.reach3d`, `sleeve_map`. Dùng cùng điểm chạm cho ảnh, phản chiếu, gợn và âm thanh. |
| Chỉ có mẫu khác hành động, bị che lâu hoặc nhìn ngược hướng | Tìm mẫu mới đúng góc. Nếu thiếu, báo giới hạn và thử một cảnh nhỏ theo lựa chọn của người dùng. | Tách rõ dữ liệu tham khảo trong `source_review`. Không ghép nhịp đi mẫu lên người đang đi sẵn. Không dùng động tác viết thay cho thả đèn. |

Đầu tiên thử 2–4 giây khó nhất của mỗi cách dựng trên tranh đã duyệt ở đúng tỷ lệ xuất. Trong Director chỉ dựng sau khi duyệt kế hoạch. Với hành động dài hơn phải xem trọn chu kỳ hoặc toàn động tác. Kiểm cả ảnh toàn và vùng phóng ở 1× trước khi nhân rộng.

## Ba cách dùng clip đã kiểm ở Hội An

Ví dụ một vai trong MotionPlan.json, hộp phải đo lại tại thời điểm thử. `start_frame` đếm từ 0. `rate` nhân tốc độ nguồn. Dùng video có tốc độ khung hình cố định.

```json
{"id":"A","kind":"human","driver":"plate","sources":[],"motion_file":"takes/a.mp4","start_frame":13,"rate":0.625,"start":12,"end":18,"walking":true,"probe":[14.9,15.4],"box":[0.48,0.46,0.61,0.84],"action":"Bước từ xa về máy qua nắng","contacts":"Chân và bóng trên đá","source_review":"Giữ người, túi, tà áo và bóng từ cùng clip. Kiểm gót và nền ở 1×."}
```

Trong `scene.frame(t, poses)`, `poses["A"]` là ảnh RGB chỉ đọc đúng thời điểm. Hàm lấy khung nguồn bằng `start_frame + (t - start) * fps_nguồn * rate`. Mốc nguyên giữ nguyên ảnh giải mã. Mốc lẻ nội suy bằng dịch chuyển điểm ảnh giữa hai khung. Không nhân tốc độ lần nữa. Tránh nội suy qua điểm cắt, che khuất mạnh hoặc nhòe đôi. Nếu clip không đủ dài, đổi đoạn hoặc tốc độ có lý do, tránh đứng hình cuối.

- **Toàn khung, hẻm vàng.** Bắt đầu ở khung 13, tốc độ 0,625× với nguồn 24 fps. Lấy `rgb = poses["A"].copy()` rồi vẽ cánh hoa và mây ngoài vùng nhân vật. Khi đổi từ lưng sang mặt, dùng góc mới thực sự có khuôn mặt.
- **Vùng ghép, đôi khách.** Cảnh 08 dùng khung 32, tốc độ 0,82×. Đo dịch máy bằng các góc nhà tĩnh, loại người khỏi vùng đo. Với nhiều độ sâu, nội suy bù theo cột, dùng `videoart.camera.sample` cho bản đồ tọa độ. Giữ cả gót và bóng chân, xóa dấu người cũ trên nền trước khi ghép. Khoá cột, tường, dây đèn. Phần đo máy và mặt nạ cần làm theo cảnh.
- **Nhóm người, phố đèn.** Cảnh 09 dùng khung 16 ở tốc độ gốc. Chọn đúng nhóm trong khung. Mỗi người vẫn có ID riêng với cùng tệp và đồng hồ. Ghép nhóm một lần. Dùng `blend_plate(nen, poses["A"], matte, affine=M)` với matte cùng kích thước nguồn, giá trị 0–1, ma trận 2×3 từ nguồn sang nền. Hình và mặt nạ cùng biến đổi. Kiểm viền khuất, đường chân trời, bóng đổ và người hậu cảnh.

Các mốc này chỉ dùng để đối chiếu. Khi có nguồn mới, đo lại. Trường `plate_region` trong biên nhận đo vùng thay đổi khi thay cả lớp dùng chung đồng hồ. Không thể suy ra mỗi người trong nhóm đều di chuyển. Xem từng ID trên phim. Video ghép hình từ Flow phải ghi là phối hợp Flow và mã.

## Khớp, nhịp và nhóm đông

1. Với clip không xuất hiện trực tiếp, đọc [measured-motion](measured-motion.md). Chọn một mẫu chi phối mỗi ID. `adult` và `child` tính rate, offset theo bước. `visitor` tính theo chu kỳ hai bước, có `height_px` để đổi dao động thân ra pixel. `lamp` và NPZ tính theo thời gian. Thay đổi chiều cao theo phối cảnh ở khâu chiếu. Ghi tốc độ, khoảng dừng và hướng trên màn hình riêng.
2. Với người đi bằng khớp, dùng `planted_path` nếu có mốc trụ đáng tin. Một đường di chuyển, một thời điểm cho cả hai chân, tay, hông và áo. Không dùng `round(t)` riêng từng chi hay lật một chân thành chân kia. Tách pha nghỉ. Kiểm độ trượt trên nền đã trừ chuyển động máy tại đầu, giữa và cuối. Kiểm quãng đi và chu kỳ chân đồng thời để phát hiện thân đi nhanh hơn chân.
3. Với người chèo, tách hai tay và thân thành ba nhóm. Chọn clip hoặc đoạn diễn khác nhau cho các vai cần phân biệt. Giữ trục mỗi mái ở mạn thuyền, cán bám tay, lưỡi đi kín vòng, ngấn nước và phản chiếu chung một đường. Kiểm nhịp xuống nước, nhấc trả và phần chìm tại mọi lần chạm. `Rowboat` phù hợp ghe xa, chèo đứng một mái.
4. Chạy `python S/scripts/motion_audit.py P`. So nguồn và quỹ đạo của các vai cùng xuất hiện. Khoảng cách dưới 0,10 là dấu hiệu cần xem lại dựa trên 5 người chèo V17–V18. Phép đo bỏ qua thứ tự thời gian, có thể báo nhầm và bỏ sót. Nếu chấp nhận dùng chung clip, ví dụ hai người thật khác nhau trong một cảnh, ghi `reuse_reason` cụ thể trên cả hai ID và xem so sánh. Nếu người dùng muốn khác nhau thì đổi mẫu hoặc cách diễn trước. Không chép cùng lời giải thích hàng loạt.
5. Chạy `python S/scripts/inspection.py P`, sau đó `python S/scripts/preflight.py P --stage motion`. Dùng `art` hoặc `final` ở bước tương ứng. Kiểm tra hồ sơ đơn thuần không cấp phép xuất. Trình riêng phải dùng `pose_input.probe(frame, actors, production=True)` trên lớp ghép cuối và lưu kết quả trong `probes`. Tránh gọi hàm dựng người khác với đường chạy thật. Thử cả ngắt chuyển động ở đúng khung, tua ngược và cạnh mép hình.
6. Giữ hồ sơ đúng với phim đang làm. Cập nhật Inventory, Prompt, MotionPlan, Doi-chieu và phụ thuộc mỗi lần thay nguồn hoặc tỷ lệ. Với đoạn được duyệt và dùng lại, ghi rõ tệp đã nén và hàm dựng thật. Đối chiếu đủ các khung giữ nguyên. Không ghi các track cũ là nguồn đang điều khiển. Một bản đo chưa qua thử trên hình ghép chỉ là dữ liệu tham khảo.

## Kiểm bản ghép trước khi giao

Xem mỗi cảnh ở kích thước thật. Chú ý tay chân biến mất, người đổi dáng đột ngột, bóng tách gót, viền sáng, tường gợn, nến đứng im, cánh hoa quá lớn và nhân vật bị che. Với phần tĩnh, so các điểm góc đã bù máy và loại đoạn bị vật khác che. Khi lỗi lặp lại sau một lần chỉnh, đối chiếu mẫu cạnh kết quả, kiểm nguồn thật đi vào hình, đổi cách ghép nếu nguyên nhân thuộc cách dựng. Chỉ thay đoạn lỗi. Ghi mốc, phạm vi đã xem và điều chưa xác nhận.
