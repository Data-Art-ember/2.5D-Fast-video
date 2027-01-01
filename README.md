# 2.5D-Fast-video

[Video Art user guide and workflow diagrams (Vietnamese)](skills/video-art/HDSD.md)

[Tiếng Việt](README.vi.md) · [**Explore the film gallery**](https://data-art-ember.github.io/2.5D-Fast-video/?lang=en#gallery) · [Download the skill](https://raw.githubusercontent.com/Data-Art-ember/2.5D-Fast-video/main/docs/video-art.zip)

Animate a landscape from a photograph or draw a story from scratch. [Try eight Pencil styles](https://data-art-ember.github.io/2.5D-Fast-video/?lang=en#pencil) then watch [Swimming in the Sky](https://data-art-ember.github.io/2.5D-Fast-video/films/boi-giua-troi.html?lang=en) and [The Road to Summer](https://data-art-ember.github.io/2.5D-Fast-video/films/duong-ve-mua-he.html?lang=en).

| [![Tà Xùa](docs/stills/ta-xua.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/ta-xua.html?lang=en) | [![Hội An](docs/stills/hoi-an.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/hoi-an.html?lang=en) | [![Swimming in the Sky](docs/stills/boi-giua-troi.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/boi-giua-troi.html?lang=en) | [![Seven Royal Tombs](docs/stills/tombs.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/tombs.html?lang=en) |
|:--:|:--:|:--:|:--:|
| [Tà Xùa](https://data-art-ember.github.io/2.5D-Fast-video/films/ta-xua.html?lang=en) | [Hội An](https://data-art-ember.github.io/2.5D-Fast-video/films/hoi-an.html?lang=en) | [Swimming in the Sky](https://data-art-ember.github.io/2.5D-Fast-video/films/boi-giua-troi.html?lang=en) | [Seven Royal Tombs](https://data-art-ember.github.io/2.5D-Fast-video/films/tombs.html?lang=en) |

[Process](https://data-art-ember.github.io/2.5D-Fast-video/?lang=en#workflow) · [Techniques](https://data-art-ember.github.io/2.5D-Fast-video/?lang=en#techniques) · [Get started](https://data-art-ember.github.io/2.5D-Fast-video/?lang=en#install)

[Try the interactive storyboard](https://data-art-ember.github.io/2.5D-Fast-video/?lang=en#storyboards). Drag the arrow on the stone bridge, then explore all seven scenes in [Fansipan](https://data-art-ember.github.io/2.5D-Fast-video/films/fansipan.html?lang=en#storyboard) or eleven shots in [Tà Xùa](https://data-art-ember.github.io/2.5D-Fast-video/films/ta-xua.html?lang=en#storyboard). Save your changes as JSON to share with the agent. The published films stay unchanged.

**[Method B for landscape films](skills/video-art/references/composite-b.md)** builds hybrid scenes from stills in code. Keep distant scenery in 2.5D layers and use 3D geometry for nearby objects that need perspective changes, shadows or occlusion. Only clearly visible moving people use isolated Flow footage. Reuse approved takes first. Local GNM or code handles background actions. Fixed people remain in the still. [Optional Matsynth materials and 3D geometry](skills/video-art/references/matsynth.md).

[Local editing and checks](skills/video-art/references/compositing.md) reuse isolated performances, recover exposed background from aligned frames and protect the rest of the picture. The planner includes the extra work and checks pilot clips. The final MP4 is checked again for edge artifacts and changes outside the edit.

[OR-Tools](skills/video-art/references/planning-and-regression.md) ranks reviewed pilots by realism and smoothness before cost and time within hard resource limits. For a complex lead, use a [dedicated Flow chroma take](skills/video-art/references/flow-v10.md). For cloth, incense, flames and flowing water, try [optional local Physika simulations](skills/video-art/references/physika.md).

**[Auto production · Chân Trời V2](skills/video-art/references/ta-xua.md)** lets you ask for a finished film without naming libraries. The agent checks each shot for shared wind, rooted reeds, floating clouds, tracked steam, Matsynth and Synth-6K B5. It checks isolated performances, saved profiles and MoCap with GNM per actor. Each effect is either tested on the actual scene or left out with a reason. The renderer compares enabled and disabled frames before encoding. Visual review still matters.

**[Motion review on the encoded film](skills/video-art/references/planning-and-regression.md#english-quick-start)** · Auto and Director compare cloud direction, rigid scenery, character movement and edges against the plan. Open a flagged moment from the storyboard to see consecutive frames. Inconclusive measurements require another look. Director retains both approvals. [See the shot checks](skills/video-art/references/motion-control.md). [Tà Xùa and Fansipan test results](benchmark/motion-review.md#english).

For a project with an inventory and MotionPlan.json, run `python skills/video-art/scripts/techniques.py PROJECT --init` once. The agent completes Techniques.json and rebuilds the inspection page. Run the same command without `--init` to find the next unfinished stage. For older multi-shot films, method B or films of 15 seconds or longer, prepare the effect plan in a new project version before re-rendering. Existing MP4s are unchanged. For multiple shots or at least 15 seconds, the agent also completes MotionChecks.json.

**[Production workflow 3](skills/video-art/references/workflow3.md)** · Auto handles intermediate reviews. Director waits for your approval of stills and motion. New productions require an open-ended inventory, one action per ID, independent review and encoded-film checks. Choose a [motion source](skills/video-art/references/hoi-an-motion.md) for each performer. Preflight is offline. For prominent moving people without a suitable local take, the agent can use [Google Flow through Computer Use](skills/video-art/references/google-flow.md). Try one video with six simultaneous panels. Review and reuse each good crop as footage or extract its motion for a rig. The grid is experimental and needs visual review. Use --legacy only for old scenes.

**[A closer look at moving subjects](skills/video-art/references/fansipan.md)** · Lock the approved camera and environment. Stabilize the matte against adjacent frames, remove stray edge color and restore foreground occlusion. The optional macOS Vision helper extracts foreground masks locally. The Python tools also work with masks you supply.

[![The Golden Bridge, half finished film, half working drawing](docs/media/cover.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/)

**Why rebuild an entire 3D world when you already have the picture?**

Share a photo and describe the moment you want to see. Video-art guides your AI agent through a [12-step plan](skills/video-art/references/prompt-studio.md) in `Prompt.md`, then helps it choose motion tools and animate the scene in Python. You get an MP4 and editable source code. Speed up the clouds without changing anyone’s stride.

**Start with a picture or an idea.** Bring your own still, or ask for a set of paintings first. Choose a wide landscape, a winter night or a close view of an action. The agent maps each subject to a movement and checks it against the finished shot. [Art direction](skills/video-art/references/art-modes.md) · [Five motion references](skills/video-art/assets/motion/README.md) · [Lessons from six scenes](skills/video-art/references/poetry.md)

**How does a hand lift a lantern without slowing the walk?** [Huế V1–V8](skills/video-art/references/hue.md) separates the two motions. The skill includes [13 example frames](skills/video-art/references/gallery.md), three reusable GNM Body motion profiles and a pre-render check for unexpected changes in walking pace. Only new captures need MediaPipe and GNM.

| **24.8%** | **6.6%** | **5.11×** |
|---|---|---|
| Less time per frame on Rice Terraces | Less time per frame on Sơn Đoòng | Speedup for light compositing alone |

[Apple M2 GPU benchmarks](#gpu) · 180 frames per scene · Before encoding

[See the before-and-after results](#results) · [Explore the layers](https://data-art-ember.github.io/2.5D-Fast-video/?lang=en#layers)

The cover pairs the film with its motion diagram. White marks fixed areas, gold shows moving details and blue traces the wind.

## Pencil · One scene, eight styles

| [![Swimming in the Sky · Hội An](docs/stills/boi-giua-troi.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/boi-giua-troi.html?lang=en) | [![The Road to Summer · Pencil 8A](docs/stills/duong-ve-mua-he.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/duong-ve-mua-he.html?lang=en) |
|:--|:--|
| **[Swimming in the Sky · 52 seconds](https://data-art-ember.github.io/2.5D-Fast-video/films/boi-giua-troi.html?lang=en)** | **[The Road to Summer · 45 seconds](https://data-art-ember.github.io/2.5D-Fast-video/films/duong-ve-mua-he.html?lang=en)** |
| A red fish swims off the page. Follow the chase through Hội An, scrub through 30 frames of the turn and compare two versions of the cat’s swipe. | As the last carriage disappears, she turns down a lane and runs to the river. Reveal the joint diagram, scrub through 36 poses and slow down the wave. |

[Pick a style and copy a prompt](https://data-art-ember.github.io/2.5D-Fast-video/?lang=en#pencil) · [15 reference plates](skills/video-art/references/pencil_art_direction_lookdev.md) · [Swimming in the Sky code](skills/video-art/assets/sky/) · [The Road to Summer code](skills/video-art/assets/pencil/hybrid/)

**[Pencil Hybrid](skills/video-art/references/pencil-hybrid.md) is the default in Auto and Director.** Pick one of eight looks or let the assistant choose. It reuses approved artwork and creates missing backgrounds, character views and props with Codex image generation first. Google Flow Images is the fallback. Code animates foot contact, hair and fabric at 48 fps. Start with just a story in video-art.

Auto checks the work as it goes. Director pauses for your approval of the drawings and plan, then of the motion. Choose **Pure Code** to draw everything in code or **Sprite** to work with pose sheets. [See the drawing and motion guide](skills/video-art/references/pencil.md#english).

> $video-art Director · Pencil 1B. Draw a 15-second tracking shot of a girl running along the riverbank. Keep her shoes planted on each stride. Let her hair and the reeds catch the same breeze.

## The Golden Bridge

![Eight moments of one stride, as a wire figure and as a finished woman in a red áo dài](docs/drawings/bridge-stride.webp)

Four people in áo dài cross the Golden Bridge. A foot that carries weight must not slide. The silk is a net of small patches, the hair moves strand by strand, and every cluster of leaves in the forest has its own root. Around the eighth second a single gust crosses all of it, and everything answers in turn. [See it move](https://data-art-ember.github.io/2.5D-Fast-video/#bridge).

## Hoàn Kiếm Lake

![One leaf swaying down to the water](docs/drawings/lake-leaf.webp)

A tree is not a sheet of paper, so the code looks for its bones, joint by joint. A few leaves let go, and each opens a ring exactly where it lands. A small boat crosses behind them, measured against the tower. [See it move](https://data-art-ember.github.io/2.5D-Fast-video/#lake).

## Sơn Đoòng Cave

![Flight paths of 24 swallows, the leader in white](docs/drawings/cave-swallows.webp)

Someone very small lifts both arms to the sun among specks of mist. The camera follows the light up through the roof, and outside the swallows are reading the turns of the one in front. [See it move](https://data-art-ember.github.io/2.5D-Fast-video/#cave).

## Rice terraces

![Sixty lines, each tracing how one stalk bends over twenty seconds](docs/drawings/rice-lines.webp)

Every stalk meets the same wind, but no two of them bow in quite the same way. Each line above is one stalk through the whole film. The slanted ridges are two gusts walking across the field. [See it move](https://data-art-ember.github.io/2.5D-Fast-video/#rice).

## Tràng An · Two egrets, two rhythms

[![Tràng An V5](docs/media/trang-an.webp)](https://data-art-ember.github.io/2.5D-Fast-video/films/trang-an.html?lang=en)

The lead egret beats its wings 13 times. The second takes 17 beats and lands 1.65 seconds later. On the river, each hand follows the oar handle. The boat moves on while rings spread from the last dip.

[Drag the slider](https://data-art-ember.github.io/2.5D-Fast-video/films/trang-an.html?lang=en) · [Film with sound](docs/media/trang-an.mp4) · [V1–V5 notes](skills/video-art/references/trang-an.md)

## Vietnam in Verse · V6

[![Vietnam in Verse](docs/media/poetry.webp)](https://data-art-ember.github.io/2.5D-Fast-video/films/poetry.html?lang=en)

Six paintings in 42 seconds. Follow two rice planters, a child riding a buffalo and a boatman. Three animated diagrams interpret 214 detected planting poses, 94 frames of riding footage and 85 rowing samples.

[Explore the film and motion slider](https://data-art-ember.github.io/2.5D-Fast-video/films/poetry.html?lang=en) · [MP4](docs/media/poetry.mp4) · [Motion data and credits](skills/video-art/assets/motion/README.md)

### [Seven Royal Tombs of Huế · V12](https://data-art-ember.github.io/2.5D-Fast-video/films/tombs.html?lang=en)

[![Seven Royal Tombs of Huế](docs/media/tombs.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/tombs.html?lang=en)

Follow one photographer through seven sites in 60 seconds. Drag the divider to see how she frames a shot, how visitors walk at different speeds, how drops strike the lake and how she climbs five steps. [MP4](docs/media/tombs.mp4) · [Motion guide](skills/video-art/references/seven-tombs.md)

### [Huế in the Rain · V8](https://data-art-ember.github.io/2.5D-Fast-video/films/hue.html?lang=en)

[![Huế in the Rain](docs/media/hue.jpg)](https://data-art-ember.github.io/2.5D-Fast-video/films/hue.html?lang=en)

Follow a mother and child across a rain-soaked courtyard. Explore the motion slider and four studies of GNM Body 3D, MoCap, rainfall and seven falling petals. [MP4 · 40 s](docs/media/hue.mp4)

## What the agent handled

| Film | Details in the scene | Frames | Positions worked out, whole film | Estimated render time |
|---|---|---:|---:|---:|
| Golden Bridge | 1,292 clusters of leaves, 1,792 patches of silk, 84 strands of hair, 39 petals, 15 birds | 900 | 1.2 million (leaves) | 2.6 min |
| Hoàn Kiếm Lake | 9,163 pieces of branch, 278 clusters of leaves, 18 falling leaves, 17 birds, 1 boat | 1,200 | 11 million (branches) | 6.5 min |
| Sơn Đoòng Cave | 1,250 specks of mist, 24 swallows, 6 drops of water, 1 explorer | 1,200 | 1.5 million (mist) | 3.1 min |
| Rice terraces | 4,200 stalks, 11 tree crowns, 3 walkers, 2 gusts | 1,200 | 5 million (stalks) | 2.7 min |
| Tràng An V5 | 24 boats along the route, 2 egrets, 12 distant birds | 450 | 10,800 (boat poses, including offscreen) | Not timed |

Positions are details × frames.

<a id="gpu"></a>

## Drawing 4,200 rice stalks in 6.12 milliseconds

Each stalk still responds to the wind in its own time. The GPU draws many stem and leaf segments at once, cutting that pass from 23.77 to 6.12 ms. Include the walkers, kitchen smoke and the rest of the scene, and time per frame falls **24.8%**.

| Scene | CPU | CPU with GPU passes | Time saved |
|---|---:|---:|---:|
| Rice Terraces V4 | 73.62 ms | 55.37 ms | **24.8%** |
| Sơn Đoòng V6 | 277.79 ms | 259.46 ms | **6.6%** |

In the cave, light compositing ran **5.11×** faster and depth mesh sampling ran **1.59×** faster. These passes account for only part of each frame.

Each sample spans three seconds at 1920 × 1280 and 60 fps. Rice edges differ slightly due to antialiasing. These timings do not establish an improvement in motion quality. The CPU experiment below has a separate baseline.

[Optional GPU guide](skills/video-art/references/gpu.md) · [Frame data and MP4 timings](benchmark/gpu/)

<a id="results"></a>

## How much work can we skip and keep every pixel?

The 11 tree crowns in Rice Terraces sit close together. Restricting tree motion to that patch saved work while keeping all 4,200 rice stalks. The Golden Bridge canopy stretches across the shot. There we precomputed mist colors, limited the area used for water highlights and shared wind calculations among needles on each branch.

| Film | Before → after (ms/frame) | Time saved | Mean peak RAM | Matching RGB frames |
|---|---:|---:|---:|---:|
| Rice Terraces V4 | 72.11 → 55.24 | **23.4%** | 277.9 → 251.8 MiB | 1,200/1,200 |
| Golden Bridge V11 | 124.99 → 120.25 | **3.8%** | 273.5 → 283.6 MiB | 900/900 |

We timed RGB generation after warm-up across three runs, with 70 frames per run for the terraces and 50 for the bridge. Peak RAM fell **9.4%** on the terraces and rose **10.1 MiB** on the bridge. A separate check of both complete films matched every uncompressed frame to its original.

**The smoke pass alone ran 8.6× faster.** At 1920 × 1080, [smoke.py](skills/video-art/scripts/videoart/smoke.py) processes just the plume and its soft edges. Mean time fell from **39.90 to 4.64 ms** across two runs of 15 calls per version. All 36 checks across different image sizes, positions and timestamps matched.

The [optimization guide](skills/video-art/references/efficiency.md) combines local processing with ideas from [NVlabs Nano-code2video](https://github.com/NVlabs/nanolize/tree/b184db3dbd47c0a0b7ee6bf2fb9164c314239319/nano-skill/nano-code2video). Agents precompute fixed inputs, share repeated calculations and can stream RGB arrays directly to FFmpeg in a single process. No Nanolize installation is needed. These results apply to the tested variants and vary with the scene.

## Blender comparison

This separate test includes writing each frame to PNG on an Apple M2 Mac with 16 GB of memory. Estimates for 20 seconds at 60 fps use 1,200 frames.

| Scene at 1920 × 1280 | Per frame | Estimated 20 seconds |
|---|---:|---:|
| Video-art · Rice Terraces | 0.135 s | 2 min 42 s |
| Blender EEVEE · 64 samples | 3.51 s | 1 h 10 min |
| Blender Cycles · 128 samples | 35.26 s | 11 h 45 min |

The Blender test field also has 4,200 stalks but differs in composition and complexity. Estimates exclude setup, coding, revisions and encoding. See [methods and limitations](benchmark/README.md).

Choose Blender when the camera must circle an object or show a side the photo never saw.

## Make your first film

Pencil also uses the Node.js packages @napi-rs/canvas and sharp. You need Node.js for this command, plus [uv](https://docs.astral.sh/uv/) and [FFmpeg](https://ffmpeg.org) to make films.

```sh
npx -y skills@1.11.0 add Data-Art-ember/2.5D-Fast-video -g
```

The installer asks which agent you use. Claude Code, Codex and Antigravity all work. Start a new session, attach a photo and try:

> /video-art Make a 15-second film from this photo. A breeze comes off the river. The curtain lifts first, then the steam from Grandma’s tea leans over.

In Codex, type `$video-art` instead. You can also [download the ZIP](docs/video-art.zip) and place the `video-art` folder in your agent’s skills folder.

## 20 motion simulation tools

### Python · 12

| For | Module |
|---|---|
| A gust that crosses the picture | `windfield` |
| Branches that swing from trunk to twig | `branches` |
| Leaves that let go, sway and land flat | `leaves` |
| Ripples and rings on water | `water` |
| A rowing boat driven by its rower | `boat` |
| Rice, grass and reeds | `grain` |
| Smoke | `smoke` |
| Footsteps along a path | `gait` |
| Birds that follow a leader | `flock` |
| A camera moving through a flat picture | `camera` |
| Sunbeams and exposure | `light` |
| Flying through an opening | `portal` |

### WebGL / Three.js · 8

[WebGL guide](skills/video-art/references/webgl.md) · [Browser example](skills/video-art/assets/webgl/scene.mjs)

| Motion | What it does | Source |
|---|---|---|
| River path | Boats turn with the river bend. | [`river.mjs`](skills/video-art/scripts/videoart/webgl/river.mjs) |
| Rowing | Arms and oars move together. | [`rowboat.mjs`](skills/video-art/scripts/videoart/webgl/rowboat.mjs) |
| Oar angle | Each blade dips, pulls and lifts. | [`blade.mjs`](skills/video-art/scripts/videoart/webgl/blade.mjs) |
| Boat wake | Ripples spread from each stroke as the boat moves on. | [`wake.mjs`](skills/video-art/scripts/videoart/webgl/wake.mjs) |
| Reflections | Ripples break up the reflected scene. | [`surface.mjs`](skills/video-art/scripts/videoart/webgl/surface.mjs) |
| Wingbeats | Wingtips follow the shoulder with a slight delay. | [`flight.mjs`](skills/video-art/scripts/videoart/webgl/flight.mjs) |
| Landing | Egrets slow down and fold their wings. | [`egret.mjs`](skills/video-art/scripts/videoart/webgl/egret.mjs) |
| Camera travel | Near objects pass faster than distant peaks. | [`glide.mjs`](skills/video-art/scripts/videoart/webgl/glide.mjs) |

Two tools come with it: `render.py` draws many frames at once, `check.py` looks for missing frames, jumps and broken sound.

Read the [library guide](skills/video-art/references/library.md) for calls and examples. The skill also carries a [12-layer prompt framework](skills/video-art/references/prompt-studio.md) and field notes from every version of the five films. The notes are in Vietnamese, and your agent can read them.

## Try it without a photo

This lake is painted entirely in code.

```sh
cd skills/video-art
uv run --with numpy --with opencv-python-headless --with pillow --with scipy --with scikit-image python scripts/render.py assets/lake lake.mp4 --seconds 8 --fps 30 --workers 4
```

## Good to know

The skill does not include an image model. Use photos and music you have the right to use. The films here are simulations made from still pictures. See [credits and scope](NOTICE.md). Code and instructions are under the [MIT License](LICENSE).

If you make a film with it, open an issue and show it. I would love to see where the wind goes in yours.

See also the [Đông Hồ folk art skill](https://github.com/Data-Art-ember/dong-ho-folk-art-generator).
