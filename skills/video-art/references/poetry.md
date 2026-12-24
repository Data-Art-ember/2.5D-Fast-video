# Việt Nam trong thơ · V1 đến V6

Bản duyệt V6 gồm 6 cảnh, 42 giây, 1.008 khung. SHA-256 của MP4 gốc là 608c4e5c1149b34762f208db68b55c2addd5871e348baf25ef6c214f59349128.
- Tranh V1–V3. Hình thiếu thống nhất và quá gần. Khóa chất liệu trước, thử xa hơn, giữ hai cảnh sinh hoạt ở cỡ trung gian để còn đọc được động tác. So bố cục cạnh nhau trước hoạt hình.
- Các vòng dựng đầu. Khói bếp ngắn và cứng, người gánh trượt, trâu giật. Theo dõi khói từ bếp lên quá mái, nở và loãng dần. Khóa chân trụ theo đường đi, giữ tải đi sau vai. Cho thân trâu truyền nhịp qua hông bé rồi mới tới đầu và cổ chân. Tách động tác chỉ tay khỏi dáng ngồi.
- V4. Còn người cấy, trâu và thuyền xa đứng yên. Kiểm từng mã ở cỡ xuất và ảnh cận, so với nền đứng yên để không tính nhầm mưa hoặc sương là chuyển động người. Dùng một đồng hồ cho chạm mái chèo, sóng và phản chiếu. Đo lại hướng đi khi lật ảnh.
- V5. Dùng [mẫu thật](../assets/motion/README.md) có chọn lọc. Gắn đèn vào tay, lập lại ánh hắt, loại vệt tĩnh. Lá chuối và lau chung gió nhưng khác độ trễ. Lá chạm nước tạo vòng sóng tại điểm chạm, lá tiếp tục trôi. Dùng Branches, FallingLeaf, Water theo từng lớp.
- V6. Cho lá hai góc đón gió riêng, sương đi sau tán theo lớp núi. Tạo sự kiện mưa trong mặt nạ nước trống, tách mái và đường. Cảnh mẫu gieo 21.600 sự kiện gồm cả thời gian đệm. Tính mật độ lại theo diện tích và thời lượng. Kiểm tra gợn ở cỡ thật sau nén. Trên đoạn hòa cảnh, cành đa chia đĩa trăng. Xem từng hình tại điểm nối, cho cành tan vào sương trước khi hiện trăng. Kiểm tra không có viền mặt nạ hoặc bóng nhân đôi.

## Cấu trúc cơ thể
Từ [Google GNM Body](https://github.com/google/GNM/blob/main/gnm/shape/README_BODY.md), áp dụng nguyên lý tách hình thể khỏi tư thế. Đo chiều dài xương một lần. Dùng acting.reach3d cho vai, tay cầm, hai chiều dài xương và hướng gập khuỷu liên tục. Nếu ngoài tầm, dịch vai. Dùng acting.sleeve_seam để truyền xoay cổ tay qua năm tiết diện tay áo, chiếu ra ảnh sau cùng. Kiểm lệch quai và nếp tay ở hai đầu động tác. Đây là hình học tự viết. Phim V6 không chạy mô hình GNM.
