# Google Flow và code · một video, nhiều ô diễn cùng lúc

Trước khi chia ô, xét cỡ vai ở cuối cú máy. Với một vai chính diễn phức tạp, dùng [V10 phông trơn](flow-v10.md). Các hướng dẫn chia nhiều ô dưới đây dành cho nhóm vai độc lập.

Đọc [phương án B](composite-b.md) và chạy `python S/scripts/flow_grid.py route P` trước. Mọi kế hoạch mới dùng `motion_policy` bằng B trừ khi có yêu cầu khác.

Dùng sau khi chốt góc máy, kiểm kê từng vai và viết tầng 8. Agent làm từ khâu chọn vai đến ghép thử, người dùng duyệt theo chế độ đã chọn. Các lệnh ở đây chạy trên máy. Chỉ bước tạo clip trên giao diện Google Flow dùng Computer Use và có thể tốn lượt.

## 1. Chọn vai ở kích thước xuất

Đọc ảnh và đường máy ở đoạn rõ nhất. Kiểm cả tư thế đầu, giữa, cuối. Với mỗi vai trong Inventory.md, ghi kích thước dự kiến trên phim, hành động cần nhìn thấy, phương án có sẵn và lý do chọn nguồn vào tầng 8. Giữ cả vai xa trong hồ sơ.

| Tình huống | Quyết định |
|---|---|
| Người đứng yên, bị che hầu hết thời gian, rất nhỏ, chuyển động khó nhận ra | Không gửi tới Flow. Giữ tĩnh có lý do hoặc dùng mẫu cục bộ cho chuyển động thấy được. |
| Người thấy rõ, hành động đọc được ở tốc độ thật, có clip hoặc mẫu đủ tốt | Ưu tiên nguồn đã có. Xem đúng trang phục, hướng, góc máy, tư thế và điểm tiếp xúc. |
| Người nổi bật cần diễn và chưa có nguồn phù hợp | Đưa vào đợt Flow. Xếp theo mức quan trọng của hành động. Chỉ đánh dấu clear và moving sau khi nhìn hình thật. Vai động vật, cảnh vật và hiệu ứng tiếp tục theo thư viện cục bộ. |
| Hai người tương tác hoặc cùng cầm một vật | Giữ chung một ô và một đồng hồ khi cần tiếp xúc. Mỗi người vẫn có ID và nhận xét riêng. Các vai độc lập dùng ô riêng. |
| Người dùng yêu cầu chỉ dùng code | Không ghép điểm ảnh từ video. Chỉ lấy dữ liệu đo nếu yêu cầu cho phép. Nếu yêu cầu offline, không dùng Flow. |

Chọn cách đưa vào phim trước khi xếp lưới. Với người đi bộ có bóng chân và tà áo, ưu tiên **plate** khi được dùng hình. Cần giữ nét tranh thì **track** dùng MediaPipe và GNM. Với tay bám mái chèo, ly hoặc ghi đông thì **hybrid** thêm ràng buộc. Xem [ba cách của Hội An](hoi-an-motion.md). Nếu chưa có vai phù hợp, bỏ qua toàn bộ bước tạo trên web.

## 2. Chia ô và chuẩn bị ảnh đầu

Một video ngang, một đầu ra. Mỗi ô chạy trọn thời lượng và có máy cố định riêng. Không chia thời gian thành sáu đoạn. Gom các vai có thời lượng và nhu cầu chi tiết gần nhau, kể cả từ các cảnh phim khác nhau. Khi có sáu động tác đủ rõ, thử **3 cột × 2 hàng**. Không thêm vai cho đủ ô.

| Số ô | Lưới ngang | Số điểm ảnh mỗi ô ở 1280 × 720 sau khi trừ mép | Gợi ý |
|---|---|---|---|
| 1 | 1 × 1 | 1280 × 720 | Cận mặt, chi tiết ngón tay, cảnh có nhiều tiếp xúc. |
| 2–4 | 2 × 1 hoặc 2 × 2 | 632 × 712 hoặc 632 × 352 | Người lớn trên phim, bước ngang hoặc đạo cụ rộng. |
| 6 | 3 × 2 | 418–420 × 352 | Vai vừa, người đi thẳng, thân và tay rõ. |
| 8 | 4 × 2 | 312 × 352 | Dáng hẹp, động tác đơn giản, thử trước. |
| 9 | 3 × 3 | 418–420 × 232 | Chỉ thử nếu còn thấy rõ điểm chạm cần dùng. |

Đây là diện tích ô. Người chỉ chiếm một phần. Ví dụ khi người chiếm 70% chiều cao ô sáu, hình còn khoảng 246 px. Nếu cần người cao 380 px trên phim, hãy giảm số hàng hoặc chọn nguồn chi tiết hơn. Kiểm cả bề ngang hành trình, mái chèo, bóng và phần tóc. Không kỳ vọng phóng to phục hồi ngón tay. Với video dọc, lệnh tự đổi số cột mặc định. Có thể chỉ định `--columns`.

Dùng một ảnh tĩnh riêng mỗi ô. Cắt từ nguồn được phép theo đúng góc máy, tỷ lệ, hướng sáng, trang phục và nền nơi sẽ ghép. Để khoảng trống cho toàn động tác. Khi giữ điểm ảnh, nền ổn định và tương thích giúp giấu viền. Khi chỉ đo khớp, ưu tiên tương phản và thấy tay chân. Lấy khung sạch sau cảnh chuyển, tránh người chưa hiện, tư thế ngược, chữ, mép cắt chân. Hình nhỏ đặt giữa ô giữ nguyên tỷ lệ. Nếu dải trống lớn, đổi cách cắt trước khi tạo. Bộ chia không tự tách nền khỏi người.

Ví dụ đây là phần bổ sung vào một vai trong MotionPlan.json, những trường khác theo [Workflow 3](workflow3.md). Mỗi đợt có tên mới. Ô đếm từ 1, trái qua phải rồi xuống hàng. Dùng số liên tiếp. Mỗi vai tương tác cùng ô dùng cùng prompt và ảnh. Chỉ thêm flow cho các vai đã chọn. Mỗi cảnh lặp lại của một nhân vật dùng ID riêng và cùng đặc điểm nhận dạng.

```json
{
  "id": "03-Mai",
  "kind": "human",
  "driver": "plate",
  "plate_layout": "matte",
  "sources": [],
  "start": 12,
  "end": 18,
  "flow": {
    "batch": "pho-co",
    "cell": 1,
    "clear": true,
    "moving": true,
    "frame": "Frames/01.png",
    "prompt": "Golden alley. She walks toward the camera, four slow steps into sunlight. The hem follows her legs and her feet stay on the stone path."
  }
}
```

```sh
python S/scripts/flow_grid.py prepare P pho-co --size 1280 720 --seconds 6
```

S là thư mục skill, P là dự án. Thay hai ký hiệu bằng đường dẫn thật. Kiểm `P/Flow/pho-co/start.png`, `prompt.txt` và `layout.json`. Xem từng ô ở kích thước thật, đối chiếu vai, tay chân và vùng trống. Sửa trước khi dùng lượt. Không đưa mã vai, tên tệp, chữ chú thích hay đường dẫn riêng vào ảnh hoặc prompt. Nếu không được dùng ảnh, có thể bỏ frame ở tất cả các ô để thử bằng chữ khi được phép. Cách này khó giữ bố cục hơn. Chỉ sửa prompt ở kế hoạch và tạo đợt mới để tránh dùng nhầm bản.

## 3. Agent thao tác Google Flow bằng Computer Use

1. Kiểm tra quyền dùng Flow, dữ liệu được phép gửi và ngân sách đã nêu. Không hỏi lại điều đã được cho phép. Director chờ duyệt tranh và phương án trước khi tạo chuyển động. Khi thiếu quyền gửi ảnh, tài khoản chưa đăng nhập hoặc cần chi vượt phạm vi đã cho, giữ gói đã chuẩn bị và báo đúng bước còn thiếu. Không tự gửi ảnh riêng, tài liệu dự án, nhạc hoặc thư mục nghiên cứu.
2. Dùng Computer Use chọn đúng tab và dự án [Google Flow](https://labs.google/fx/tools/flow) trên trình duyệt người dùng. Đọc giao diện hiện có. Chọn ô nhập chuẩn, Video, Frames, thêm **start.png** làm ảnh mở đầu. Chỉ dùng Text to Video nếu không có khung đầu. Đặt đúng hướng, thời lượng và **1 đầu ra**. Dán đúng một prompt từ prompt.txt cho cả bảng. Đừng chọn sáu biến thể. Nếu giao diện cắt mép, sửa ảnh đầu cho đúng tỷ lệ trước.
3. Kiểm tra mô hình, độ phân giải, giá hiển thị và số đầu ra ngay trước khi tạo. Tạo một lần cho đợt này. Chờ đúng kết quả, không bấm lại khi đang chờ. Tải bản gốc bằng nút của Flow, ghi dự án, phiên bản, chi phí thực tế nếu thấy, tên clip và đợt vào nhật ký tại máy. Không gửi ra ngoài hoặc đăng phim. Khi giao diện thay đổi, xem [cách tạo video](https://support.google.com/flow/answer/16353334?hl=en) và [khả năng từng mô hình](https://support.google.com/flow/answer/16352836?hl=en). Google không bảo đảm từng ô sẽ diễn độc lập.
4. Xem video tại tốc độ 1×. Kiểm số ô, vị trí, tỷ lệ và mép ở đầu, giữa, cuối và lúc hoạt động mạnh. Nếu máy tự di chuyển, người đổi ô hoặc có cắt cảnh, giữ lại các ô dùng được. Không ghép ô lỗi. Khi tỷ lệ hoặc thời lượng sai, kiểm lại tệp tải. Nếu không đủ lượt, ghi rõ các vai còn thiếu, không tự chọn nguồn kém phù hợp.

## 4. Tách, xem lại từng người và liên kết

```sh
python S/scripts/flow_grid.py split P pho-co downloaded.mp4
```

Bộ tách kiểm kích thước, đồng hồ và số khung, bỏ tiếng và tạo `Flow/pho-co/cells/01.mp4` cùng các ô khác. `index.json` lưu vùng cắt và dấu nhận diện nội dung. Bộ tách dùng lưới cố định, không nhận biết mặt, đường chia bị trôi hay người đi lẫn ô. Kiểm lại cả clip đã tách bên cạnh ảnh kế hoạch. Với plate, xem hình và bóng bàn chân. Với track và hybrid, đo **trên ô đã cắt** bằng capture_body.py. Đọc [cách đo](measured-motion.md). Dùng số khung thực của ô làm giới hạn, tách theo người nếu có nhiều người. Nếu xử lý tiếp dữ liệu khớp, giữ nguồn truy được bằng source_sha256.

Khi dùng hình người, tạo một video mặt nạ cùng kích thước, tốc độ và số hình với ô đã tách. Trong dòng review của người đó thêm `"matte": "masks/03-Mai.mkv"` sau khi đã kiểm. Khi được yêu cầu chỉ đo từ Flow, ghi `measure_only: true` cho vai.

Agent cập nhật từng dòng trong `cells/review.json` sau khi xem. Đổi decision từ pending sang accept hoặc reject. Ghi finding theo sự thật, gồm mốc thời gian, hướng, điểm chạm, giới hạn. Với track hoặc hybrid thêm trường track là tệp NPZ tương đối từ P. Với plate không có track. Không tự đánh dấu đạt theo số khung.

```sh
python S/scripts/flow_grid.py bind P pho-co P/next-plan.json
```

Đối chiếu bản kế hoạch mới rồi lưu phiên bản cũ và đưa bản đã kiểm thành MotionPlan.json. Lệnh bind không ghi đè. Ô bị loại vẫn chặn dựng. Chỉ chuyển vai cần làm lại sang batch mới, đánh số lại từ 1, gom với vai khác còn thiếu nếu phù hợp. Giữ nguyên các ô đã đạt. Nếu nhiều ô lỗi, giảm xuống 2–4 ô hoặc tách riêng vai khó. So hiệu quả bằng **số vai dùng được, lượt thực tế và thời gian sửa**, kể cả lần tạo lại.

## 5. Ghép thử trước khi dựng dài

Trong `frame(t, poses)`, dùng `videoart.casting.unpack(poses[id])` cho matte hoặc packed. Ghép RGB đã nhân độ phủ lên nền sạch theo [hướng dẫn B](composite-b.md). Với plate cũ chưa tách, dùng videoart.blend_plate trên RGB và mặt nạ gốc.

Thử 2–4 giây khó nhất hoặc trọn chu kỳ --> so clip và hình ghép ở tốc độ thật --> kiểm bàn chân, bóng, tóc, vai, điểm cầm và viền --> cập nhật inspection.py, motion_audit.py và preflight.py theo Workflow 3. Sau bản ghép đủ thời lượng, dùng cast_sheet.py và xem lại phim nén. Nếu dùng trực tiếp hình Flow, ghi rõ phần hình lấy từ Flow và phần dựng bằng mã.

## Khi đã có ảnh đầu và prompt riêng cho từng cảnh

Nếu người dùng yêu cầu một clip cho mỗi cảnh, giữ nguyên ảnh, prompt và số clip. Sau khi chọn ảnh, kiểm lại tên cảnh, chế độ tạo chuyển động, tỉ lệ, số giây, số kết quả và chi phí ngay tại nút gửi. Cấu hình có thể trở lại mặc định khi chuyển ảnh. Kiểm clip đã có trước khi gửi lại. Nếu tải thất bại, thử tải bản gốc từ chính kết quả đã tạo. Không tự mua thêm tín dụng hoặc nâng cấp. Đối chiếu khung đầu, kích thước, số hình và thời lượng sau khi tải. Dùng quy trình [Fansipan](fansipan.md) cho nguồn đơn hoặc cặp tương tác.
