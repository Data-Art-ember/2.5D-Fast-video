# Tự tìm kỹ thuật và tài nguyên khi cần

Agent chủ động nghiên cứu khi gặp vật liệu mới, chuyển động sai, thiếu dữ liệu hoặc khi người dùng yêu cầu. Dùng lại kết quả phù hợp đã kiểm chứng. Nếu người dùng yêu cầu ngoại tuyến, chỉ dùng nguồn cục bộ. Không gửi ảnh hoặc dữ liệu riêng tư vào truy vấn tìm kiếm.

## Nguồn khởi đầu theo vấn đề

| Vấn đề | Nguồn và câu hỏi cần trả lời |
|---|---|
| Tóc, áo, gió | [Disney Animation – Frozen](https://disneyanimation.com/publications/simulating-wind-effects-on-cloth-and-hair-in-disneys-frozen/) và [Tangled](https://disneyanimation.com/publications/directing-hair-motion-on-tangled/). Vùng nào được điều khiển, vùng nào chuyển động theo quán tính? |
| Nét vẽ và vật có khối | [Disney – Meander](https://www.disneyanimation.com/technology/meander/). Cách giữ nét vẽ nhất quán qua nhiều tư thế? |
| Ánh sáng | [Pixar RenderMan – Only a Dream](https://renderman.pixar.com/only-a-dream). Làm sao tách chủ thể bằng ánh sáng mà không tạo viền chói? Đây là hướng dẫn trên trang RenderMan. |
| Lá cứng hoặc rừng dợn | [NVIDIA GPU Gems 3, chương 16](https://developer.nvidia.com/gpugems/gpugems3/part-iii-rendering/chapter-16-vegetation-procedural-animation-and-shading-crysis) và [chương 6](https://developer.nvidia.com/gpugems/gpugems3/part-i-geometry/chapter-6-gpu-generated-procedural-wind-animations-trees). Tách độ cứng thân, nhánh, ngọn và nhịp riêng như thế nào? |
| Phân chia prompt | [Hailey, tranh bốn mùa](https://x.com/HaileyAILabs/status/2134916299461697566) và [chuyển động](https://x.com/HaileyAILabs/status/2134916304247070964). Đâu là phần giữ cố định khi dựng chuyển động? |

## Cách dùng

Mô tả lỗi bằng dấu hiệu nhìn thấy → tra nguồn gốc như trang kỹ thuật studio, bài SIGGRAPH, tài liệu phần mềm, kho chính thức → đọc phần liên quan → rút nguyên lý tối thiểu → thử trên đoạn khó → đối chiếu ở tốc độ thường. Khi cần tìm thêm, ghép đối tượng + lỗi + kỹ thuật bằng tiếng Anh, ví dụ “cloth hem collision walking SIGGRAPH”, “foot sliding contact animation”, “painterly temporal coherence”, “cloud advection parallax”.

Ưu tiên vật liệu, bộ xương, chu kỳ đi, âm thanh và công cụ đã có trong dự án. Với tài nguyên bên ngoài, kiểm tra nguồn chính chủ, phiên bản, giấy phép sửa, phân phối và yêu cầu ghi công. Ghi URL, tác giả, ngày kiểm tra, phần đã dùng và kết quả thử trong dự án. Nếu không rõ quyền, dùng phương án tự tạo phù hợp. Bài viết công khai về công nghệ không cấp phép sao chép phim, nhân vật, nhạc hay mã nội bộ. Không tuyên bố đã dùng phần mềm của studio khi chỉ học nguyên lý. Nếu nguồn không mở được, ghi rõ và tìm nguồn khác.
