# Working with the pencil kit

Run these commands from the video-art root. The Pencil kit is part of the same installation. Requires Node with @napi-rs/canvas and sharp, Python with numpy and opencv-python, FFmpeg with libx264 and FFprobe. Set PY to the interpreter path, NODE_PATH to installed modules if needed. Run scripts/style.py all to verify the plates. The lookbook links are relative. The 15 Antigravity studies are included with permission for reference. The MIT code licence does not cover them.

## Drawing tests and legacy studies

    node scripts/render.cjs assets/run.cjs frames proof 0 1.875 4.98 8.66
    node scripts/render.cjs assets/run.cjs film test.mp4 0 96
    python3 scripts/qc.py test.mp4 --frames 96 --fps 48

Supply your own CommonJS timeline with exports.seconds, exports.cuts (increasing cut times in seconds) and exports.make. make() returns a draw(timeInSeconds) function returning packed RGB24. Default 1344 × 756 at 48 fps. The film range arguments are integer frames [start, end). The renderer sets PENCIL_ROOT. Keep draw seekable and seed all randomness. Use a fresh movie path. JOBS=1 saves memory. CRF=17 is the default quality. Mix original or authorized audio after picture lock.

## What can be reused

**Rà khung hình chớp.** Khi chạy `scripts/qc.py`, thêm `--cuts 96 240` nếu cảnh mới bắt đầu ở khung 96 và 240, đếm từ 0. Xem lại ba khung liên tiếp quanh mỗi mốc trong `flash_candidates`. Mục `fraction` cho biết tỷ lệ điểm ảnh sáng hơn hoặc tối hơn cả hai khung bên cạnh trên 42 mức xám ở ảnh thu nhỏ. Cánh chim bay nhanh cũng có thể tạo tín hiệu này.

**Review one-frame flashes.** Pass `--cuts 96 240` for shots starting at zero-based frames 96 and 240. The scan skips windows across cuts and lists up to ten candidates by affected area. Inspect the adjacent frames around each hit. The 224 × 126 scan can miss small details or flag fast motion. Candidates are review cues and do not change the exit status.

* assets/engine/Chay/scene.cjs is a complete 1B run example. Its local clock covers 0–10 seconds. Reset shot-local time or regenerate wind samples for longer takes. The 1B actor needs a new pose plan for other actions. Do not claim an automatic character generator.
* assets/pencil/pen.cjs and engine/src/graphite.cjs provide pressure, wash, hatch and grain. The 2× paper process requires a 2688 × 1512 canvas. Call paper(canvas,0) for full color or paper(canvas,1) for dark stock. Omitting the second argument preserves the fixed 1B demonstration accent mask.
* Prefer one cached canvas per static depth, fractional panning, reused clipping tiles and cloth details. Recompute only dynamic contours and contacts. Pipe RGB to FFmpeg. A worker precomputes stock once per take. Adjacent frames share geometry seeds. Cache rigid details in local coordinates and animate their anchors.
* assets/engine/Chay/stride.cjs measures 303 scene units per beat. Test planted sole displacement against the same point on the road after accounting for camera translation. scripts/videoart includes the shared stride, wind, Synth-6K texture and optional MatSynth surface routines. Use MatSynth only with real material maps. No maps or motion models are bundled.
* The drawing engine imports the shared video-art primitives, wind field, stride and texture library. See assets/materials/LICENSE for the B5 source credit.

## New films in Workflow 3

Start with [Hybrid and the art queue](pencil-hybrid.md). Use the Python SideView example or the Canvas bridge below. For a JS scene, expose a Python isolate function that sends only the requested pose to a neutral-background drawing. Export RGB at the requested crop size. Test all visible groups before art. Legacy drawing-only examples can use explicit pure-code.

Set S to the installed video-art directory. Keep project code separate. Use Node with @napi-rs/canvas and sharp accessible through NODE_PATH. For a local npm installation, set NODE_PATH to the absolute path to node_modules, then source "$S/scripts/env.sh". This checks dependencies without installing packages.

1. Follow [Workflow 3](workflow3.md). Choose the plate with scripts/style.py. Record its basename and an observation under the corresponding key in MotionPlan.json, for example "styles": {"pencil-1B":{"01_jp_pencil_b.jpg":"The fine grey hatching leaves space around the warm jacket."}}. Write your own observations. Keep wide, night, close or custom alongside it for framing if desired. If using two media, list both and set each shot's pencil field to its chosen key. Review the transition separately. Use code_only for a code-only brief. Only set pencil_composite to true on an explicit user request for pasted footage. The code_only restriction always wins.
2. For a drawn cast, give each moving subject its own driver "pencil", sources ["motion/lead.npz"], source_review, contacts, action, times, box, walking flag, two probe times and joint_groups mapping names to distinct point indices. Save np.savez(path, time=seconds, points=xy) with at least eight varying, finite samples, increasing seconds and shape [samples, landmarks, 2]. Start at zero and cover the last frame and probes. Use a named group for each visible action. Walking humans need left_leg and right_leg plus interval files of unwrapped beat counts. Keep GNM sources as track or hybrid. Test for foot sliding, off-axis swimming, reversed elbows, wrong paw orientation, contact timing and detached shadows as applicable.
3. Give scene.py these two lines. Include film.cjs, imported project modules and other assets in dependencies. Keep a single timeline. Run inspection.py, preflight.py and review_gate.py as usual.

    from videoart.pencil import canvas
    frame = canvas("film.cjs")

4. Export W, H and make() from film.cjs. The worker sets PENCIL_ROOT to the video-art root. make() creates a reusable drawing context and returns a synchronous function (seconds, poses, gain) returning a packed RGB24 Buffer. Read poses[actorID] on each draw, including the perturbed joints at probe times. Read gain.wind, gain.steam and other applicable effect switches inside the draw, never in a one-time cache. Use the requested preview height from VIDEOART_PREVIEW_HEIGHT when applicable. Keep stdout for RGB. Use stderr for logs.
5. Use scripts/render.py with --stage motion, art and final. Each worker keeps one Node process. Start with one worker. Use the same cast, timeline, probes, approvals, audio and encoded evidence as other films. Run scripts/qc.py on the delivery MP4 as an extra cadence check. A standalone render.cjs test cannot sign off a production film.

## Quick start on the editing machine

From the film folder, set F to the video-art skill directory. Run the following in bash or zsh. The environment script searches for an existing Python environment in the project and respects PY and NODE_PATH. It installs nothing.

    source "$F/scripts/env.sh"
    node "$F/scripts/check.cjs"
    "$PY" "$F/scripts/style.py" 5B > selected.json
    node "$F/assets/engine/Chay/contact.cjs" > steps.json

Read selected.json and inspect its sample image. Require assets/medium.cjs and call medium(ctx, record, seed) with the JSON object. Call stock(width,height) once on a static background, edge(path,weight,accent), value(path,color,strength), shade(x,y,rx,ry,angle) and guide(x,y,X,Y) as appropriate. p exposes the underlying pressure brush. All eight recipes have a mark-level smoke test. The complete example actor and river were drawn for 1B. A new direction still needs its own shot design.

| Direction | Preserve when directing and drawing |
| --- | --- |
| 1 | Paper stays warm and light. Use fine crosshatching, muted scenery and very few colored shapes. |
| 2 | Break the outline at sunlit edges. Let wet pigment pass the ink line. Leave white gaps in the wash. |
| 3 | Mass dark shapes first. Lift light out of the charcoal and reserve a single color cue if needed. |
| 4 | Stack colored strokes over low-opacity warm washes. Carry the sunset into the shadows. |
| 5 | Keep notebook rules fixed under the drawing. Crosshatch twice in blue. Limit red to small cues. |
| 6 | Treat the page itself as shadow. Pick out contour light with chalk and pool amber near its source. |
| 7 | Build depth with terracotta and sepia hatching. Let raised forms catch white chalk. |
| 8 | Project guides toward actual vanishing points with guide(). Use sharp fine contours and one warm focal accent. |

For motion, use assets/layers.cjs for a per-worker cache. Build a single memo with useMemo(). Each memo(key, factory) constructs its layer lazily. The cache(width,height,draw,scale) helper passes the painter a canvas context and pen once and returns a function taking target, x, y, width and height. Preserve fractional positions and avoid quantizing camera motion. Make the key specific to the drawing, lighting and scale. Never use a different cache key for every frame.

For a new cast with artist-supplied poses, pin each pose at the same hip and neck and mark its contact frames before reuse. Retain a separate 48 fps clock for the camera and attached effects. For foreground feet, hands or physical contact, solve the joint and prop path at output frequency. Time spent designing new poses and time spent encoding are separate measurements.

The original contact test covers the bundled run cycle. For the Hybrid profile and depth turn run both checks in assets/pencil/hybrid. For another gait, update the anchors, limb lengths and assertions with it. For a new film, compare the actual impact frames and shadow to the planned event on both sides of each cut. A successful decode establishes timing only.
