# Bộ khung tự viết prompt cho từng cảnh

For new films in both modes, use [workflow 3](workflow3.md). Write the three sound and action sections per shot inside the 12-layer prompt. Set workflow to 3 and include timeline in MotionPlan.json. Reuse reference IDs across cuts. Render motion and art previews before final. Record observed timings from the encoded film and run sync_qc.py before delivery. Keep legacy plans readable.


[Chọn A hoặc B](art-modes.md). Mỗi tranh đã chọn phải có [bảng mã chuyển động](motion-inventory.md) trước tầng 6. Tầng 11–12 đối chiếu từng mã, kể cả mép ảnh, vùng nước và các đoạn hòa cảnh.

Agent tự biên soạn trước khi tạo tài nguyên hoặc viết mã. Dùng cấu trúc hai lượt hình và chuyển động. Đây là mẫu tổng hợp cho video-art. Nếu người dùng chỉ muốn prompt, trả hai prompt hoàn chỉnh và chỉ dẫn kiểm tra, không dựng. Với dự án sản xuất, luôn tạo hoặc cập nhật Prompt.md trong thư mục dự án. Không đòi người dùng tự điền. Khi sửa phiên bản, cập nhật chỗ đổi, giữ các phần đã duyệt. Không tự thêm tiết mục để điền đủ mẫu.

Trong tầng 8, liên kết mã cần gió, lau, mây, hơi, Matsynth hoặc Synth-6K với [bảng kỹ thuật](ta-xua.md). Ghi nguồn diễn hoặc lựa chọn MoCap và GNM theo từng vai. Ở tầng 11–12 chọn hai mốc bật, tắt từng lớp, vùng neo đã trừ chuyển động máy và kiểm chứng trên phim nén. Agent tự hoàn thành các bước này khi được giao dựng trọn phim.

## Tầng 1–3 · Chốt ý đồ

1. **Yêu cầu.** Viết một câu nêu nơi chốn, chủ thể, hành động chính, điều mắt thấy lúc mở và lúc kết. Ghi thời lượng, tỷ lệ, tốc độ, đầu ra, điều cấm. Tách yêu cầu gốc, dữ kiện quan sát, giả định có thể thay đổi. Nếu mâu thuẫn, ưu tiên chỉ dẫn mới nhất cho đúng phần bị sửa.
2. **Đọc ảnh.** Lập bảng gồm tên lớp | vùng x,y từ 0 đến 1 gốc trái trên | phía trước/sau | điểm bám | bị che bởi | vùng phải vẽ bù | độ nét khi lên gần. Kiểm tra vật đã nằm trong nền để tránh nhân đôi. Ghi nguồn sáng, hướng bóng, tiêu điểm, đường chân trời và màu ở vùng sáng, trung gian, tối.
3. **Chọn cách dựng.** Ghi cái gì giữ bằng ảnh thật, cái gì cần ảnh mới, lớp vẽ, khớp hay hình khối 3D. Ước lượng vùng bị lộ, độ phóng lớn nhất, mức lệch giữa các lớp. Có địa danh thật thì tra cứu và xác minh nguồn trước khi thay cảnh. Không đưa ảnh riêng tư vào tìm kiếm. Nếu máy vượt ảnh mà thiếu mặt khuất, đổi đường bay hoặc tạo tài nguyên bổ sung theo quyền được cấp.

## Tầng 4–5 · Prompt A cho hình và tài nguyên

Viết thành lời chỉ dẫn dùng được độc lập. Nếu ảnh đã đạt, A là chỉ dẫn bảo toàn và phân lớp. Không gửi tạo lại ảnh chỉ để hoàn tất quy trình.

> Tạo hoặc giữ [loại hình, địa điểm, thời điểm, tỷ lệ]. Điểm nhìn [độ cao, hướng, cỡ cảnh]. Mắt đi từ [A] qua [B] đến [C]. Tiền cảnh [vật, góc, vùng chiếm, độ nét]. Trung cảnh [chủ thể, kích thước tương đối, tư thế đầu, khoảng trống để di chuyển]. Hậu cảnh [độ sâu, sương, đường chân trời]. Giữ [hình học, danh tính, họa tiết]. Ánh chính từ [hướng], bị [vật] che, hắt lên [bề mặt]. Mô tả [màu, độ nhám, nét vẽ, độ tương phản] bằng dấu hiệu nhìn thấy được. Tránh [lỗi cụ thể].
>
> Chuẩn bị riêng [nền sạch], [lớp tách có biên mềm hoặc cứng], [vùng nối ngoài biên], [mặt nạ che], [độ sâu]. Mọi lớp chung phối cảnh và điểm đăng ký. Để trống [vùng sẽ dựng bằng mã]. Với mỗi tài nguyên mới viết prompt con ghi đầu vào, phần duy nhất được thay, vùng khóa, đầu ra và cách so khớp.

Kiểm tra ảnh tĩnh trước khi viết B cuối cùng. Chồng các lớp ở tư thế đầu, thử vị trí xa nhất và gần nhất. Nếu bị hở, sai tỷ lệ, bóng đôi hoặc mất chỗ cho hành động, sửa A ngay. Ghi lại các mốc đo trên ảnh đã chọn.

## Tầng 6–10 · Prompt B cho tác nhân dựng chuyển động

6. **Nhịp phim.** Viết bảng giây bắt đầu–kết thúc | điểm nhìn | hành động dẫn | phản ứng phụ | âm thanh | dấu hiệu đạt. Có nhịp vào, cao điểm và dư âm. Không buộc mọi vật bắt đầu hoặc dừng cùng lúc.
7. **Máy và che khuất.** Ghi máy cố định hay di chuyển, vị trí đầu–giữa–cuối, tiêu cự, tốc độ, điểm phải còn trong khung, thứ tự vượt qua vật gần, thời điểm đổi điểm nhìn. Nêu cách nối vùng mới. Chọn mốc gần và xa để kiểm tra chiều sâu.
8. **Một phiếu cho mỗi chuyển động.** Điền [tác nhân] → [điểm bám] → [đường đi, hướng, biên độ theo phần trăm khung hoặc đơn vị thật] → [gia tốc, độ trễ, cách thả] → [biến thiên riêng] → [bóng, phản chiếu, va chạm] → [dấu hiệu sai]. Tách chuyển động nền liên tục khỏi sự kiện. Không biết con số thì ghi khoảng thử và cách chọn sau khi xem.
9. **Ánh sáng và vật liệu.** Nêu vùng phát, vùng nhận, vật chắn, độ tán xạ, lúc máy thay đổi phơi sáng. Kết nối bóng với tư thế và điểm tiếp xúc. Nước lưu tọa độ va chạm. Vải có điểm neo. Tránh đổi sáng toàn ảnh để giả chuyển động cục bộ.
10. **Âm thanh và triển khai.** Tách nền liên tục, âm thanh do hành động và nhạc có quyền dùng. Ghi khoảng cách, vang, chuyển không gian, thời điểm kết. Chốt thứ tự xử lý, thư viện cần dùng, dữ liệu riêng của cảnh và hàm theo thời gian tuyệt đối. Ghi điều gì sẽ xảy ra khi tua hoặc kéo dài.

## Tầng 11–12 · Prompt C cho tự kiểm và chỉnh sửa

11. **Kiểm tra chéo trước khi chạy.** Tự trả lời bằng bằng chứng. Chỗ nào dễ lộ ảnh ghép nhất? Điều gì đứng yên nếu tắt tác nhân? Vùng nào bị phóng quá mức? Chuyển động nào giành chú ý? Có chi tiết được duyệt bị mất? Chọn ba rủi ro cao nhất hoặc ít hơn khi cảnh đơn giản. Cho mỗi rủi ro, ghi mốc, vùng cắt, phép thử và hướng sửa nếu thất bại. Dựng thử đoạn khó ở độ phân giải đích.
12. **Đóng vòng.** Xem ở tốc độ thật, soi 1:1, nghe điểm nối, kiểm MP4 cuối. Nếu sai, ghi phạm vi, nguyên nhân, thay đổi nhỏ nhất và thử lại cùng thời điểm. Chỉ xuất toàn phim khi các đoạn thử đạt. Không tự chấm điểm cảm tính. Với bản sửa, viết một đoạn rõ “Giữ … Thay … Không để tái diễn … Đối chiếu ở …”. Ghi phần chưa kiểm được.

Đọc [hai ví dụ điền sẵn](prompt-examples.md) và [Mùa vàng](mua-vang.md). Khi giao cho công cụ, chỉ gửi phần cần thiết của A hoặc B cùng tài nguyên liên quan. Không gửi cả hồ sơ nội bộ cho công cụ tạo hình.

Ở tầng 10–12, ghi phần tính trước, vùng được xử lý, khoảng đệm và cách đối chiếu theo [hướng dẫn dựng nhanh](efficiency.md).

## WebGL · 6–12

For each subject record motion, pause and contact times. Check near and far views at 1×, reverse seeking, spacing through turns and reflection alignment. Use the [Tràng An checklist](trang-an.md).

## Huế V8 · Các bước cần ghi vào hồ sơ
Tầng 1–5 mở [ảnh mẫu](gallery.md) trước khi mô tả tranh. Tầng 6–10 lập MotionPlan.json theo [mẫu](hue.md), chọn nguồn cho từng vai, điểm trụ, khớp và ánh phản chiếu. Tầng 11 xuất pha bước và chạy preflight trước bản đầy đủ. Tầng 12 xem lại MP4, đối chiếu nửa giây và một giây trên từng đoạn đi, ghi rõ chỗ ngoài khả năng kiểm tra.

## Trang phục có tà
Tầng 4–5 ghi mẫu áo, họa tiết, viền, nếp và phần phải giữ. Tầng 6–10 chỉ rõ nguồn xương, góc máy, vị trí ghim, chân nào chạm vải, độ trễ, tỷ lệ và phần chuyển động độc lập. Tầng 11–12 thử cùng một bước có và không có vải, kiểm mép áo, bóng và bàn chân qua hai lần đổi trụ. Xem [quy trình](hybrid-cloth.md).
