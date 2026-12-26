# Matsynth và camera phối cảnh

[Matsynth](https://github.com/xirtus/Matsynth) tạo dữ liệu vật liệu. Hình khối, camera, ánh sáng, chuyển động mây và mặt nạ người do bộ dựng xử lý. Đây là tùy chọn cục bộ. Kiểm tra bộ bản đồ sẵn có trước khi cân nhắc cài đặt. Không tự tải trọng số, không gọi dịch vụ.

Khi đã có CLI tương thích, thử `matsynth preset cobblestone_floor_01 --size 1024 --out maps`. Kiểm tên thật bằng `matsynth list`. Chạy trong thư mục riêng. Hậu tố mặc định của bộ 1K là diff, nor_gl, disp và rough. Đường dẫn có dạng `maps/cobblestone_floor_01_diff_1k.png`.

```python
from videoart.matsynth import material, sample
from videoart.projection3d import Mesh, world, screen
surface = material("maps", "cobblestone_floor_01")
p = world(640, 486, 6.2)
mesh = Mesh()
mesh.frustum((416, 442, 260), (412, 446, 510), 7.0, .32, 2)
vertices, indices = mesh.arrays()
```

`surface` chứa độ nghiêng theo hai trục, chi tiết nổi và độ nhám. Dùng `sample(surface, u, v)` với hai lưới tọa độ UV hoặc nạp dữ liệu lên GPU. Khóa vân vào bề mặt theo tọa độ thế giới để tránh trượt. Pha nhẹ chi tiết với màu ảnh và kiểm chớp khi máy đi xa. Thử nghiệm nên xuất thêm góc không có màu ảnh để soi hình khối.

`Mesh` dùng khung chuẩn 1280 × 720, tiêu cự 930 px, trục Y hướng lên và Z dương về phía cảnh. Đổi tọa độ ảnh về khung này trước khi dựng. Mỗi đỉnh gồm XYZ, UV, mã vật liệu và mã lớp. Chọn một hệ đơn vị cho độ sâu, chiều dày và hành trình máy. Các hàm grid, frustum, roof, lathe và steps trả lưới thông qua arrays. Đây là công cụ dựng khối từ kích thước do người dựng cung cấp. Nó không tự suy mô hình hoàn chỉnh từ ảnh.

Kiểm tra theo chuyển động. Mặt sàn và bóng cần chung điểm bám. Giữ cạnh thẳng của cột, cầu, mái. Cho thác mây trôi trong vùng riêng, thử cả dòng xuống và cuộn ở chân. Khôi phục mái sau tóc từ ảnh có dữ liệu phù hợp và ghi nguồn thay thế. Đo thời gian với cùng số khung, tốc độ, bộ mã hóa, số luồng dựng và cùng nguồn người. Tách thời gian tạo vật liệu và chuẩn bị hình khỏi xuất video. So sánh lại ở tốc độ thật.

## Ba phép thử khi camera chuyển động

1. Thử máy ngang ở hai đầu và giữa hành trình. Với nền lát đá, bề mặt nhận bóng và mặt gạch phải chung đường chân trời và có độ sâu gần nhau. Khi chiếu ảnh từ máy gốc, tính tọa độ đọc màu từ vị trí 3D tại từng điểm ảnh. Nội suy thẳng bốn góc ảnh qua hai tam giác lớn có thể kéo méo mạch gạch. Với máy tham chiếu của `projection3d.world` và trục Y hướng lên, có thể dùng đoạn GLSL này.

   ```glsl
   // P in reference camera coordinates. Units correspond to a 1280 x 720 plate.
   vec2 q = vec2(640., 360.) + 930. * vec2(P.x, -P.y) / P.z;
   vec3 albedo = texture(original, q / vec2(1280., 720.)).rgb;
   ```

2. Tắt màu và nhìn từ một góc xiên. Nếu đỉnh núi cắt vào mây, chỉnh hình khối hoặc giới hạn khe mây theo độ sâu. Khi có vệt quanh mái hoặc cột, kiểm tra chỗ độ sâu nhảy đột ngột. Dùng mặt chiếu bóng chung cho mây xa để tránh vệt kéo dài trên trời.
3. Bật lại màu. Kiểm tra cả dải ảnh khi một người rời vị trí và nền sau tóc lộ ra. So các vùng chuyển động với cạnh đứng yên bên cạnh. Xác nhận hướng dòng mây trước, sau đó xem độ tự nhiên của chi tiết, bóng và điểm tiếp xúc. Một số đo đúng hướng không đủ chứng minh chuyển động đẹp.

## Chống lặp ở thác mây và nước

Phân biệt hai lỗi. Nếu mảng sáng trở lại đúng nhịp, kiểm tra thời gian có quay về đầu hay không. Cho dòng chảy đi liên tục trên dải vân dài hơn hành trình trong cảnh. Giữ mép đá và cầu đứng yên. Thay đổi tốc độ theo vị trí, cho dòng cuộn nhẹ ở chân thác. Kiểm tra biên vùng đọc trong toàn bộ hành trình.

Nếu các cụm chi tiết giống nhau xếp đều, thử [bộ trộn B5](../assets/materials/cloud_b5.frag) chuyển từ [Synth-6K](https://github.com/IanCadle/synth-6k/blob/c3bd764e9b9a18cf568a855a601a5259a0316e6a/shaders/s6k/s6k_runtime_living.slang#L235-L379) theo [giấy phép MIT](../assets/materials/LICENSE). Tùy chọn này trộn ba vùng của một mẫu. Chỉ tính dải vân một lần. Giữ cùng hạt giống cho cả cảnh. Chuyển động theo thời gian do bộ dựng điều khiển.

Ví dụ với OpenGL 3.3 và ModernGL sẵn có, dùng mảng NumPy `tile` kiểu uint8, xám 192 × 192, hai đầu nối được, sáng tối quanh 128. Lấy chi tiết từ vùng mây sạch đã loại ánh sáng nền. `skill` là đường dẫn Path đến thư mục video-art. Hàm trả lại mảng xám 960 × 1920 theo thứ tự rộng × cao.

```python
def cloud_strip(skill, tile):
    import moderngl as gl
    import numpy as np

    assert tile.shape == (192, 192) and tile.dtype == np.uint8
    ctx = gl.create_standalone_context(require=330)
    try:
        vertex = """#version 330
        out vec2 uv0in;
        void main(){
            uv0in=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
            gl_Position=vec4(uv0in*2.-1.,0.,1.);
        }"""
        frag = (skill / "assets/materials/cloud_b5.frag").read_text()
        program = ctx.program(vertex_shader=vertex, fragment_shader=frag)
        src = ctx.texture((192, 192), 4, np.repeat(tile[:, :, None], 4, 2).tobytes())
        src.filter = (gl.LINEAR, gl.LINEAR)
        src.repeat_x = src.repeat_y = True
        src.use(0)
        program["pattern"].value = 0
        target = ctx.simple_framebuffer((960, 1920), components=4)
        target.use()
        ctx.vertex_array(program, []).render(vertices=3)
        raw = target.read(components=1, alignment=1)
        return np.frombuffer(raw, np.uint8).reshape(1920, 960)
    finally:
        ctx.release()
```

Đối chiếu cùng máy, cùng dòng chảy, cùng mặt nạ. Một bên xếp mẫu lặp, một bên dùng dải vân mới. Trừ chuyển động máy trước khi đo độ giống nhau ở thời điểm vân có thể quay lại. Kiểm soát cả độ nét, nhấp nháy và hướng chảy. Chỉ giữ khi cảnh có lợi. Cần thử riêng trên nước thật vì vệt bọt và phản chiếu có hướng.
