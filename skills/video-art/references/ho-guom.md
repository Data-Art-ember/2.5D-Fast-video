# Hồ Gươm V1–V2 · Cành rũ, lá rơi, mặt hồ và ghe chèo

| Vòng | Quan sát | Nguyên nhân có bằng chứng | Khi gặp cảnh tương tự |
|---|---|---|---|
| V1 | Cành động cả cụm, giống tờ giấy vò. | Kéo cả lớp cành bằng một trường biến dạng. Hai điểm cách 40–120 px chỉ khác nhau 0,22 (0 là y hệt, 1,4 là độc lập). | Không chỉnh thêm thông số. Đổi hẳn cách làm: dò xương, dựng cây có gốc, mỗi đoạn một dao động. |
| V1 | Hình giật nhẹ ở khung 250, 500, 750, 1000. | Khung khóa của bộ nén trên ảnh nhiều chi tiết, sai khác gấp 5,09 lần khung bên cạnh. | Xuất với --one-keyframe, kiểm lại bằng dòng rhythm của check.py. |
| V2 | Mức khác nhau giữa hai điểm gần nhau đạt 0,99. | Dùng Branches: cành nặng chậm, cành mảnh nhanh, góc cộng dồn từ gốc ra ngọn. | Đo mức khác nhau trước khi xem bằng mắt. Tương quan vận tốc không đủ để kết luận vì gió chung luôn kéo nó lên cao. |
| V2 | Thân cành rời gốc. | Đoạn rất ngắn bị ghi hai đầu về cùng một chỗ rẽ. | Luôn xem chỗ rẽ gần gốc ở cỡ 1:1 lúc gió mạnh nhất. |
| V2 | Khớp cành to bị răng cưa. | Gai ngắn trên thân tự xoay. Điểm ảnh ở ranh giới nhận nhầm đoạn. | Giảm góc của đoạn ngắn và dày. Chia điểm ảnh theo số đông quanh nó. |
| V2 | Bụi đen quanh nhà xa. | Trả chi tiết nền theo từng điểm ảnh rời. | Chỉ trả mảng liền khối, lọc nền tĩnh một lần trước khi dựng. |

Số đoạn 9.163 và các hệ số trên thuộc riêng phim này.

## Prompt mẫu cho cảnh mới

**A · Tách hình.** Tách cành thành một lớp có độ trong. Vẽ bù trời, nhà và nước phía sau. Tách cụm lá riêng, ghi điểm cuống bám vào cành. Đánh dấu cạnh khung nơi cành đi vào, đó là gốc. Khóa nhà, tháp, đảo và bờ. Vẽ mặt nạ mặt nước, trừ mọi thứ đứng trong nước.

**B · Điều khiển.** Gió chung chỉ là tác nhân, mỗi cành một phản ứng. Lá bám đúng đoạn cành, thêm rung riêng. Lá rời cành khi gió tới, chao qua lại, nằm phẳng dần trước lúc chạm. Vòng sóng bắt đầu đúng điểm và thời khắc chạm. Ghe lấy cỡ từ một vật đã biết kích thước ở cùng khoảng cách. Mái chèo vào nước ở phía trước, đẩy về sau, nhấc lên rồi mới đưa về. Người đổ theo tay đẩy. Ghe nhanh lên khi đẩy, chậm lại khi thu. Tốc độ thật quan trọng hơn việc đi hết khung.

**C · Kiểm.** Xem 1:1 chỗ rẽ gần gốc, đỉnh gió, tám tư thế trong một nhịp chèo. So lúc mái chạm nước với tâm vòng sóng. So vùng khóa trước khi nén. Đo khung liền kề trên MP4 cuối. Đọc [hướng dẫn dùng mã](library.md#ho-guom).
