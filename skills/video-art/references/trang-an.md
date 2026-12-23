# Tràng An V1–V5 · Chuyển động trên sông

Bản được duyệt là V5, 15 giây, 450 khung hình, 2304 × 1708. SHA-256 của MP4 gốc là f1a0e0ae83a91a709a67ec86558a385e48b2fc9b269986423db38ff4fe92a15d. Bản web nén riêng. Mô phỏng dựa trên ảnh 768 × 569, không dùng làm phép đo thực địa.

| Vòng | Dấu hiệu và nguyên nhân | Cách sửa và phép thử cho ảnh khác |
|---|---|---|
| V1 | Hai luồng thuyền tiến đều. Vệt sóng có cùng độ sáng, trông như đường kẻ. | Tách mặt nước và thân thuyền, dùng màu và độ trong của vệt sóng theo tuổi. Kiểm tra nhấc mái rồi tua ngược. |
| V2 | Đổi nhịp chèo và kích thước đã phân biệt thuyền. Ở xa, bước dọc ảnh cố định khiến thuyền trượt ngang ở khúc cua. | Đo quãng đường trên mặt nước có xét phối cảnh. So từng đoạn thẳng và cong, không chỉ hai đầu. |
| V3 | Mặt nước quá sáng làm thuyền như đang nổi trên không. Phóng ảnh làm mờ đá và lá. | Bám bóng tiếp xúc vào đáy, chiếu phản xạ cùng góc máy, giới hạn tăng nét theo vùng. Hạ độ sáng phản xạ khi cần. Kiểm tra viền núi ở cuối lần trôi mây. |
| V4 | Các nhóm thuyền giãn ra, gió qua ruộng, đôi cò hạ cánh lệch nhau. Hai con vẫn có chung nhịp tuần hoàn. | Tách lịch động tác theo từng chủ thể. Cảnh này bỏ người trên bờ theo ý người dùng. Đừng áp dụng quyết định đó cho mọi cảnh. |
| V5 | Thân người đã nghiêng nhưng tay chưa nối cán. Cánh chỉ lệch pha. | Gắn bàn tay vào cán, giải khớp khuỷu, đồng bộ góc bản chèo và tiếp nước. Viết từng đợt vỗ, xen lượn. Thử góc cận và toàn cảnh để so bóng, mép nước, chân tiếp đất. |

## Bổ sung vào Prompt.md trước khi viết mã
- Tầng 1–5. Đánh dấu vật đã nằm trong ảnh, vùng nền phải bù, mốc chân trời, mặt nước và vị trí đáp. Chọn ảnh tĩnh, khớp 3D hoặc shader cho từng lớp. Kiểm tra góc ảnh có đủ để máy tiến.
- Tầng 6–9. Mỗi đối tượng có lịch tăng tốc, nghỉ, hãm và tương tác riêng. Ghi mốc lực phát sinh, nơi phản ứng còn lại, điểm bám và hướng bóng. Ví dụ V5 có 13 và 17 nhịp vỗ, đầu cánh trễ 78 ms, đáp lệch 1,65 giây. Đây là thông số nghệ thuật riêng.
- Tầng 10–12. Kiểm tra khoảng cách cùng luồng theo chiều dài thân, tốc độ theo quãng đường, va chạm và biên bờ mỗi khung. So ở tốc độ 1×, tua ngược, dừng tại lúc tiếp xúc. Quay cận bằng cùng phép chiếu cho cả nền, sóng, phản chiếu và chủ thể. Chỉ xuất sau khi sửa lỗi.

## Dùng thư viện
Xem [WebGL và Three.js](webgl.md). Khi làm sơ đồ âm bản, dùng đúng thời gian và hình học gốc, tô màu riêng đối tượng, khớp, nước và gió. Gộp phim và sơ đồ cùng khung hình trước khi cắt bằng thanh kéo. Phải phân biệt đường minh họa với dữ liệu vật lý đo được.
