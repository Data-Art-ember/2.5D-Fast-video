# How the speed figures were measured

Machine: Apple M2, 8 CPU cores, 10 GPU cores, 16 GB memory. Each time covers drawing one frame and saving it as PNG.

| Picture | Size | Seconds per frame | Compared with the rice film |
|---|---|---:|---:|
| Rice Terraces, 2.5D | 1920 × 1280 | 0.135 | 1 |
| Blender 5.3.1 EEVEE, 64 samples | 1920 × 1280 | 3.51 | 26 times longer |
| Blender 5.3.1 Cycles, 128 samples, denoised, Metal GPU | 1920 × 1280 | 35.26 | 261 times longer |

The other films took 0.154 s (Sơn Đoòng, 1920 × 1280), 0.175 s (Golden Bridge, 1920 × 1080) and 0.326 s (Hoàn Kiếm Lake, 1920 × 1042) per frame. The branch skeleton of Hoàn Kiếm Lake also needs about 25 seconds of preparation, once.

## All four films against EEVEE

The same Blender field, rendered again at each film's own size (mean of four frames after the first).

| Film | Size | 2.5D | EEVEE | Ratio |
|---|---|---:|---:|---:|
| Rice Terraces | 1920 × 1280 | 0.135 s | 3.51 s | 26 |
| Sơn Đoòng | 1920 × 1280 | 0.154 s | 3.44 s | 22 |
| Golden Bridge | 1920 × 1080 | 0.175 s | 3.11 s | 18 |
| Hoàn Kiếm Lake | 1920 × 1042 | 0.326 s | 3.03 s | 9 |

The Blender scene stays the same rice field, so the last three rows compare different subjects. To repeat them, change 1280 in `blender_field.py` to the height you need.

## What this does and does not show

- The Blender scene is a plain field of 4,200 moving stalks with one sun and five hills. It is simpler than the film. It has no people, smoke, clouds or birds.
- Samples, hardware and scene design change the result a lot. Read 26 and 261 as estimates for this one comparison.
- The Blender figure is the mean of three frames after the first. The first frame took 10.3 s in EEVEE and 128.5 s in Cycles because Blender compiles and loads data.
- The 2.5D figure is the mean of 20 frames after setup.
- Modelling, layer preparation and video encoding are not included on either side.
- Blender can move the camera anywhere. A 2.5D film can only show what the photo saw or what was painted in.

## Run it

```sh
uv run --python 3.13 --with bpy==5.3.1 python benchmark/blender_field.py EEVEE 64 3 /tmp/field
```

```sh
uv run --python 3.13 --with bpy==5.3.1 python benchmark/blender_field.py CYCLES 128 3 /tmp/field
```

The Cycles command asks for a Metal GPU. The four films' source photos are not in this repository, so time the included lake scene or your own project:

```sh
PYTHONPATH=skills/video-art/scripts uv run --with numpy --with opencv-python-headless --with pillow --with scipy --with scikit-image python benchmark/time_scene.py skills/video-art/assets/lake
```
