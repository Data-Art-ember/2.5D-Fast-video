# The videoart library

[Phương án B và cách tách người](composite-b.md) · [Vật liệu Matsynth và khối 3D](matsynth.md)

Read before coding and pick only what the scene needs. Everything runs on the CPU with numpy and OpenCV. `Branches` also needs scipy and scikit-image. Pictures are RGB `uint8` arrays (height, width, 3), masks are `float32` from 0 to 1, coordinates start at the top left, time is in seconds. The functions simulate motion on a picture with estimated depth. They do not invent geometry hidden behind objects.

## Try it

From the skill folder, with [uv](https://docs.astral.sh/uv/) and FFmpeg installed:

```sh
uv run --with numpy --with opencv-python-headless --with pillow --with scipy --with scikit-image python scripts/render.py assets/lake lake.mp4 --seconds 8 --fps 30 --workers 4
uv run --with numpy --with opencv-python-headless --with pillow python scripts/check.py lake.mp4 --seconds 8 --fps 30 --size 1280x720 --silent
```

`assets/lake/scene.py` paints a lake entirely in code and combines branches, leaves, water, a boat and birds. `assets/demo/scene.py` combines camera, light, an opening and a flock. Use a new output name each time. Package the skill next to the project and point PYTHONPATH to its scripts folder.

## Modules

| Module | What it does | Main calls |
|---|---|---|
| `airflow` | One gust crossing the frame | `Wind(peak, width, crossing, direction, center)`, `.pulse`, `.shift` |
| `layers` | Paints far to near through masks | see `scripts/layers.py` |
| `videoart.camera` | Moves a camera through a picture with depth | `projection(depth,(W,H),shift,forward,pitch,focal,span)`, `sample(rgb,maps)` |
| `videoart.light` | Drifting light shafts, eye-like exposure | `illuminate(rgb,beam,t,…)`, `exposure(rgb,stops)` |
| `videoart.portal` | Shows a far scene through an opening | `reveal(front,outside,opening,maps,visibility,stops,spill)` |
| `videoart.flock` | Birds that follow a leader, bank and glide | `swallows(rgb,t,start=…,duration=…,count=…,turns=…)` |
| `videoart.grain` | Stalks with their own stiffness and delay | `Grain(roots,lengths,width,winds,seconds)`, `.draw`, `.geometry` |
| `videoart.smoke` | Kitchen smoke that ages and drifts | `smoke(rgb,t,source,winds,height=…,boost=…)` |
| `videoart.gait` | Footsteps along a path in perspective | `Walk(points,stride)`, `.pose(steps)` |
| `videoart.branches` | Finds the skeleton of a branch layer and swings every segment from its parent | `Branches(rgba,winds,seconds,edges=…)`, `.pose`, `.draw`, `.attach`, `.carry`, `.loose` |
| `videoart.leaves` | A leaf that lets go, sways and lands flat | `FallingLeaf(xy,surface,size,winds,width=…)`, `.touch`, `.drop` |
| `videoart.water` | Wind ripples and rings on still water | `Water((W,H),horizon,shore,mask)`, `.ripples`, `.rings`, `.draw` |
| `videoart.boat` | A rower whose stroke drives the boat | `Rowboat(waterline,px_per_metre,x,speed,direction=±1)`, `.catch`, `.release`, `.draw`, `.reflect` |

## Notes that save time

**Camera.** `depth` is inverse depth, near is brighter. Positive shift moves the sampling centre right and down. `forward * depth` must stay below 1. Lower `span` to leave a margin. Split near objects into their own layer where depth jumps.

**Light and openings.** Light the source plate first, then project. Do not project `front` before `reveal`. White in `opening` is the hole. `outside` is already at output size. Set `spill=0` to inspect the edge.

**Flock.** Each turn is time, width (both as a share of the duration) and vertical offset (as a share of the height, down is positive), for example `turns=((.25,.14,.12),(.65,.17,-.10))`. There is no collision avoidance, so inspect crossings.

**Grain, smoke, gait.** Build once outside `frame(t)`.

```python
import numpy as np
from airflow import Wind
from videoart import Grain, smoke, Walk

winds = [Wind(peak=6.6,width=1.25,crossing=3.2,center=.5),
         Wind(peak=15.1,width=1.48,crossing=2.75,center=.5)]
rng = np.random.default_rng(32)
roots = np.column_stack([rng.uniform(0,320,600),rng.uniform(420,540,600)])
crop = Grain(roots,rng.uniform(36,108,600),960,winds,20)
route = Walk([(440,510,120),(510,380,85),(485,325,62),(550,270,43)],stride=.13)

def layers(rgb,t):
    bg = smoke(rgb,t,(585,215),winds,height=70,boost=19)
    pose = route.pose(t*1.4)
    return crop.draw(bg,t),pose
```

`Walk` takes (x, y, projected height) points and a running step count. It returns foot, knee, shoulder and load poses. It does not draw a person.

<a id="ho-guom"></a>
**Branches.** Pass an RGBA layer the size of the frame, alpha not premultiplied. `edges` names the sides where branches enter, main side first. Use `("bottom",)` for a tree growing upward. `winds` accepts `Wind` or `(Wind, strength)`. Set `cache` to an `.npz` path in the project so later processes skip the setup. A 1974 × 1042 layer with 9,237 segments took about 23 seconds to prepare on an Apple M2. Call `pose(t)` once per frame and pass it to `draw` and `carry`.

**Leaves, water, boat.** Feed `leaf.drop` straight into `Water.rings`. Anything standing in the water must be outside the water mask. Measure pixels per metre from an object of known size at the same distance. Use `boat.catch(k)` and `boat.release(k)` for the oar sound too.

Paint in this order: background → far birds → `boat.reflect` → `water.draw` → `boat.draw` → floating leaves → branches → leaves on branches → falling leaves.

**Render and check.** `render.py --workers N` draws frames in parallel. `--one-keyframe` avoids a small jump at codec keyframes. `check.py` decodes the file and prints a `rhythm` line that points at unusual steps between frames.

See [rendering and safe local effects](efficiency.md) for active_region, smoke bounds and RGB output.

## WebGL 2 · Three.js

[API and example](webgl.md) · [Tràng An V1–V5](trang-an.md) · [ES modules](../scripts/videoart/webgl/index.mjs)

## Việt Nam trong thơ V6
- [Mẫu chuyển động](../assets/motion/README.md) và [điều khiển nhân vật, vải, lửa](direction-tools.md). Với cận cảnh, dùng reach3d và sleeve_seam theo [hướng dẫn khớp](poetry.md).
- Tạo một lần events = impacts(mask, duration=7, density=12, seed=42). Mặt nạ hai chiều chỉ chứa nước. Mật độ tính trên 1.000 pixel nước mỗi giây. events(t) trả x, y, tuổi tính bằng giây. Tuổi âm vẽ giọt tiến tới điểm này. Từ 0 đến 0,65 giây mở vòng dẹt, làm mờ theo tuổi và cắt theo mặt nạ từng khung để tránh thuyền. Tắt bằng mật độ 0.
- through_mist(before, after, fog, mask, u) hòa hai khung RGB cùng cỡ qua ảnh sương trung tính tại vùng nhạy cảm. Mặt nạ mềm H×W từ 0 đến 1, u từ 0 đến 1. Ngoài vùng vẫn hòa bình thường. Kiểm từng hình ở giữa.

## Huế V8
See [the recipe](hue.md). `videoart.profile` supplies cached adult, child and lamp motion with NumPy. Only fresh capture uses MediaPipe and Google GNM Body. `beat`, `check_stride` and `sleeve_map` handle timing and projecting arm segments. `canopy` and `rain_contact` handle localized wind and wet contacts. Keep the artist references separate from project inputs.

## Tà áo nhìn từ sau
Dùng `videoart.back_panel` để tính trước chuyển động và `videoart.hem_offsets` để lấy độ dịch theo từng điểm trên tranh. [Đầu vào, cách gọi và giới hạn](hybrid-cloth.md).

## MotionPlate · [Hội An](hoi-an-motion.md)

`videoart.footage(path)` returns a cached MotionPlate for constant-fps footage. Use clip.read(i) for a source frame or clip.sample(index) for fractional time. RGB samples are read-only. Copy before painting. In Workflow 3 obtain the same sample directly from poses[id] for a plate actor. Use blend_plate(background, source, mask, affine=M) to align and composite the performance with a soft mask, or camera.sample for a nonlinear map. Measure camera drift and masks per shot. Never apply a walking profile on top.

## [Google Flow](google-flow.md)

flow_grid.py prepare --> Computer Use trên trang Flow --> split --> xem từng ô và đo khi cần --> bind. Khi dùng plate, mỗi poses[id] là ảnh của ô đã tách. Dùng blend_plate và mặt nạ theo cảnh. Khi dùng track hoặc hybrid, đo chuyển động trên từng ô trước khi đưa vào bộ dựng.

[Ổn định viền và xử lý vật che](fansipan.md) · Dùng `videoart.steady_matte` trên ba khung cùng hệ tọa độ, rồi `videoart.clean_plate` với mặt nạ vật ở phía trước. Đọc ảnh qua OpenCV thì đổi BGR sang RGB một lần tại đầu vào. Kết quả đã nhân độ phủ, đọc bằng `videoart.casting.unpack`.

<a id="chan-troi"></a>
## Chân Trời V2 · gió, cỏ lau, mây, vật liệu và hơi nóng

Đọc [chọn kỹ thuật và thử từng lớp](ta-xua.md). Tất cả thời gian dùng giây tuyệt đối, tọa độ ảnh tính bằng pixel. Chuẩn bị một lần ngoài vòng lặp.

```python
from videoart import Wind, WindField, Reeds, cloud_drift, rim_alpha, steam, gain
from videoart import bake_b5, surface_light
from videoart.matsynth import material, sample

air = WindField((Wind(1.3, .55, .9), Wind(4.2, .7, 1.1)), speed=.68)
tips = Reeds(roots, lengths, width, air, seconds=6, start=0, seed=19)
maps = material(folder, name)
atlas = bake_b5(maps, (1536, 1024), seed=19)
```

Gió hướng phải khi speed dương. Khi đổi chiều, đặt speed âm và direction=-1 cho các cơn tương ứng. Gọi `air.travel(t, x, start=t0, lag=.1)` với x chuẩn hóa 0–1. Dùng `air.edges(t, origin=t0)` cho GPU. Dịch theo khoảng cách, không cộng dồn theo số khung. Với cảnh dài, tính Reeds theo khoảng diễn liên tục, giữ thời điểm bắt đầu tuyệt đối.

```python
vertices = tips.bend(rest_xy, t)
dx, dy = cloud_drift(air, t, bank, spill, origin=t0, rate=1.0, lift=.7, fall=.45)
cloud_rgb = cv.remap(plate, xgrid-dx, ygrid-dy, cv.INTER_LINEAR,
                     borderMode=cv.BORDER_REPLICATE)
detail = sample(atlas, u_big, v_big) if gain("synth6k") else sample(maps, u, v)
lit = surface_light(cloud_rgb, detail, surface_mask, light=(.5, .3, .4))
```

`rest_xy` có dạng N × K × 2. Dùng ảnh bông riêng, nền đã bù và các đỉnh thực tế. Với lưới GPU lấy `tips.angles(t)` cho thân và phần ngọn. `bank`, `spill` và `surface_mask` là ma trận trọng số, tổng hai vùng mây tại một điểm không quá 1. `xgrid` và `ygrid` là tọa độ float32. Giảm fall nếu đèo trông như nước đổ. Tránh kéo người, núi, đường hoặc thân cây theo vùng mây.

B5 nhận ô vân xám uint8 ghép được hai mép hoặc bốn kênh float của material. Dùng cùng tỷ lệ chi tiết vật lý ở cả hai nhánh, ví dụ `u_big = u * maps.shape[1] / atlas.shape[1]` và tương tự cho v. Giữ vùng lấy mẫu trong biên vân lớn. Nếu chống lặp cho mây, trộn chi tiết với màu mây trước khi chiếu. Không tính lại B5 mỗi khung. Dùng `gain("synth6k")` để chọn giữa mảng chống lặp và mảng gốc khi vẽ, kể cả với bộ nhớ đệm. `surface_light` áp dụng pháp tuyến, độ nổi và độ nhám tại vị trí thẳng hàng với ảnh.

```python
from videoart import clean_plate
alpha = rim_alpha(alpha, (cx, cy, rx, ry), depth=18, clearance=55, protect=fingers)
packed = clean_plate(source_rgb, alpha, occluder=near_mask)
# After projecting and compositing the cup, before foreground occlusion and text:
for seed, track in enumerate(rim_tracks):
    steam(frame_rgb, t, track, air, height=82, seed=seed, occluder=front_mask)
```

Chỉnh vành ở hệ tọa độ nguồn với màu gốc, protect là mặt nạ boolean bảo vệ ngón tay. Giới hạn clearance trong vùng hơi cũ đã kiểm. Mỗi track chứa các hàng `(giây, x, y, bán kính ngang)` sau chiếu ở khung xuất. steam ghi ngay trên RGB uint8, ngừng ngoài khoảng đã đo. Mặt nạ vật che dùng uint8, 255 che hết. Dùng track mới khi cắt góc. Với hơi nước sẵn có còn nguyên, giữ lớp gốc nếu đẹp hơn.
