# Pencil Hybrid · Từ một ý tưởng đến chuyển động

**Auto và Director đều chọn Hybrid khi người dùng chọn Pencil.** Giữ lựa chọn chất chì trong [tám trường phái](pencil.md). Nếu đã có tranh phù hợp, kiểm tra và dùng lại. Khi thiếu tranh, agent mở công cụ tạo ảnh tích hợp của Codex trước. Google Flow chỉ dự phòng cho **ảnh tĩnh** gặp lỗi. Mã điều khiển từng khớp, nhịp thở, tóc, bóng và đạo cụ ở 48 hình/giây. Người dùng có thể chọn Pure Code để vẽ toàn bộ bằng mã hoặc Sprite để dùng bảng tư thế. Chỉ đổi phương pháp theo yêu cầu hoặc khi đã được giao quyền quyết định.

Ví dụ ở cảnh đường tàu, dựng đường, ray và con hẻm thành nền. Đặt tàu sau trụ và thanh chắn. Tàu đi hết, đèn đổi, thanh chắn nâng lên, mắt cô gái nhìn về hẻm rồi vai, hông và chân mới xoay theo. Tính độ thu nhỏ theo phối cảnh. Đọc chuyển động chân tương đối với mặt đường, kể cả khi máy quay đang lia.

**Auto** tự thực hiện các lần kiểm, sửa và xuất. **Director** cho người dùng xem tranh đánh số, lớp trước sau, kế hoạch và đường đi trong `Doi-chieu.html` rồi chờ duyệt lần một. Sau khi dựng nháp chuyển động, cho xem đoạn khó ở tốc độ thật và chờ duyệt lần hai. Duyệt lại phần bị thay đổi. Cả hai dùng chung kiểm duyệt độc lập, âm thanh và bàn giao của [Workflow 3](workflow3.md). Không tạo HTML so sánh các lần thử. Không tự đăng phim.

## Operating contract for the agent

Pencil is one medium in video-art. Run the following sequence in **both** modes. Respect a narrower brief, the user's chosen style, frame rate and ownership. Default to 48 fps for new films. Keep the work in a project folder `P` outside the installed skill `S`. A standalone project needs no Antigravity folders, session, master video, node_modules from another film or prebuilt pose sheets.

| Stage | What to do and what to check |
|---|---|
| 01 | Open the chosen style sample and lookbook. Lock paper, pressure, colour, light and scale. Ask once about style only under the rules in [Pencil](pencil.md). |
| 02 | Write the 12 layers of Prompt.md, including timed intent, cues and the way each event ends. |
| 03 | Break down each shot into fixed details, articulated subjects, props, actions and occlusions. Describe the visible contact and the thing it touches. |
| 04 | The agent writes PencilScenes.json from that breakdown. Name shared designs once. Request only absent art. Compile the queue below. |
| 05 | Run the still loop. The first choice is Codex image generation. Only a failed still may move to Google Flow Images. |
| 06 | Inspect at 1:1. Check character identity in profile and from behind, scale, outline, fingers, shoes, background margins, perspective, empty areas and occluders. Rework failures before motion. |
| 07 | With real plates, finish the nine-cell observations, Inventory.md, object IDs and layer order. Build the usual interactive board. Director waits for the user's actual first approval of art and proposed action before coding animation. |
| 08 | Compare eligible methods by action. Use [OR-Tools allocation](planning-and-regression.md) with measured alternatives when useful. Retain code for drawn actors. Rebuild the board with the selected plan, review independently and bind the first approval to unchanged decisions. |
| 09 | Prepare the pose tracks and a separate drawing function for each moving lead and prop. Inspect isolated contact strips before full rendering. |
| 10 | Reuse fixed layers and masks. Build foreground occlusion, paper, perspective, subpixel camera, common wind, shadows and light. Apply the normal technique and motion checks for long or multi-shot films. |
| 11 | Preview the hardest contact, cut or turn. Inspect adjacent frames. Correct visibility, heel roll and prop timing before a long encode. |
| 12 | Encode the full motion pass. Watch it at 1×. Director waits for explicit approval two before the art and final passes. Review the art draft and repair weak shots. |
| 13 | Get an independent visual critique of the draft. Recheck flagged actions after revisions. A fresh reviewer must also examine the encoded final as required by Workflow 3. |
| 14 | Match the requested size, default 48 fps, cue timing, original or authorized sound and total length. Decode the result, inspect cuts, run delivery checks and disclose any unverified steps. |

## Still queue

Interpret the script as an agent. Do not ask the user to fill forms, run commands or operate a second application for routine work. Adapt [this example](../assets/pencil/hybrid/PencilScenes.json). In `PencilScenes.json` name the style, direction, cast and movable props. Shots carry an ID, reusable plate ID, a brief for the view, layers ordered from back to front and actions by layer. Specify a different plate ID when the camera or viewpoint changes. Use optional `min_size` in pixels for a required minimum. A generation target near 2K is a preference. Report the actual dimensions.

```sh
python "$S/scripts/pencil_plan.py" "$P"
python "$S/scripts/pencil_assets.py" "$P" next
```

The four-shot example yields seven drawings. Three clean settings, one train, one character design in several views, one neutral profile and one close-up. The design guides the other drawings. A shot with no hero needs no design. A code-drawn actor can move over a single accepted background. For a minimal or custom brief, write `PencilAssets.json` directly, without PencilScenes.json.

```json
{"style":"1B","direction":"Warm ivory, fine graphite, afternoon light.","assets":[
  {"id":"river","role":"background","brief":"Level river path, bridge on right, empty pavement in foreground. 16:9."}
]}
```

`next` supplies the prompt, the lookbook plate to inspect, already approved references, expected role and image source. The **agent** calls the image tool. Python records decisions and checks files. There is no hidden API key, internet call or model download in the renderer.

1. Reuse an approved still when it actually matches. Copy it inside P first. Respect offline requests by setting `offline: true` before planning. An offline queue only accepts local reuse. Keep faces, identity references and the contents of private artwork within the user's permissions.
2. For a missing image with source `codex_imagegen` invoke the built-in Codex `image_gen` tool with the returned prompt. Use its standard skill for generation or edits. The word “imagen” in the request refers to this host tool. It does not select a specific Google model. Inspect the supplied references before use. Retain palette and proportions across jobs. Use a clean filename per new candidate inside P. Do not use style plates as finished shots or send unrelated inputs.
3. If a technical attempt fails, first fix a prompt or crop that can be corrected locally. If Codex is unavailable, fails technically, or its output still fails inspection, log `fallback` for this ID with an accurate reason. Use Computer Use on the user's authorized Google Flow session in **image** mode, one still at a time. Check the visible model, account, permissions and cost first. Respect limits, refusals and upload restrictions. No silent paid upgrade, evasion, Flow Video, inferred free credits or sign-in on the user's behalf. Reuse approved local images or report the exact missing prerequisite if both routes fail.
4. Inspect the actual file before `accept`. Record the real source and an observation. Use `--source reuse` for existing supplied art. Do not register a failed image. Repeat `next` until complete. Every unrelated job still starts with Codex. Keep `PencilReceipts.json` together with the brief and images. Use `pencil_plan.py P --refresh` after editing the shot breakdown. Content, prompt or reference changes invalidate the dependent work. Retain valid independent drawings.

```sh
# Example after a real Codex success
python "$S/scripts/pencil_assets.py" "$P" accept river river.png --source codex_imagegen --note "$OBSERVATION"
# Alternative for an unresolved failure on the same job, before acceptance
python "$S/scripts/pencil_assets.py" "$P" fallback river technical-error --note "$REASON"
# After the agent actually produces and reviews the replacement still
python "$S/scripts/pencil_assets.py" "$P" accept river replacement.png --source google_flow_image --note "$OBSERVATION"
```

## Bind the drawing to the film

Use `pencil_method` in MotionPlan.json and the breakdown. Choices are `hybrid` (default), `pure-code` and `sprite`. Old all-code projects without a still manifest can set `pencil_method` to `pure-code`. The existing `code_only: true` flag also selects Pure Code. It skips the image queue and uses a code-rendered frame as the storyboard plate. `driver: hybrid` is an unrelated joint constraint option. Neither still source authorizes video compositing. Only an explicit user request can enable `pencil_composite`.

For Hybrid or Sprite, list each shot's `pencil_assets` from the queue and `z_order` as **all** its Inventory IDs, back to front. Multiple shots can share a design but each inventory entry has a unique ID. Set `image` to the local file of the accepted plate. Add `dependencies` for masks, audio and other external files used. Include the method, links to every accepted drawing and order in the ordinary board via `inspection.py`. Keep the existing approval and fingerprint rules. A changed file can require a new review. Never use the fixture reviews from tests in production.

## Actions and reuse

| Action | First choice and limits |
|---|---|
| Walk | Sampled Anime Pilot Walk_Loop with constrained planted soles. The data and [licence](../assets/pencil/hybrid/LICENSE-anime-pilot.txt) ship in the skill. |
| Run and stop | V2 contact timing, knee solve and toe roll. Slow down the moving road with the stride. Filter only airborne arcs. |
| Idle or turn | Use breathing, gaze, then shoulders, hips and feet. The calibrated depth turn uses perspective projection and a back-view drawing. |
| Hair, hems, accessories | Use `trail.cjs` for short damped chains. Keep the attachment fixed, use substeps and the same wind clock. |
| Difficult action | Compare measured MoCap joints, GNM or a new rig when suitable. They drive the drawing. Use named joint groups and test visible contributions. |
| Close-up or machine | Work locally on eyelids, wrist and fingers. For a barrier, use a fixed hinge, travel limits and the actual rear of the train as the release cue. |

A runnable starting point for a 1-second profile walk on a reviewed `river.png` is [side_view.py](../assets/pencil/hybrid/side_view.py). Copy it to a new project's scene.py and bind the `walker` ID. The example is 960 × 540 for a fast check. Supply the standard 12 layers, inventory, timing, visual checks and reviews. Use one interpreter with NumPy, Pillow and OpenCV plus Node.js with @napi-rs/canvas and sharp, FFmpeg and FFprobe. Set `PY` and `NODE_PATH` as in [the drawing guide](pencil-engine.md). The renderer can run entirely locally after still preparation.

```sh
python "$S/scripts/pencil_track.py" "$P/walk.npz" walk --frames 48
python "$S/scripts/inspection.py" "$P"
python "$S/scripts/preflight.py" "$P"
# After the plan and, in Director, the first user review
python "$S/scripts/pencil_probe.py" "$P"
# Repeat on real encoded contact frames, with a fresh output name
python "$S/scripts/pencil_probe.py" "$P/final.mp4" --first 11 --crop 245 345 150 150 --out "$P/shoes.png"
```

Copy the printed driver fields into the actor. The side rig uses two hip/knee/ankle groups, two shoulder/elbow/wrist groups and a world anchor. Separate walk, run, idle and stop windows are calibrated to this costume. Plan new contact timing for other dimensions, long actions and changes of direction. The [four-shot study](../scripts/videoart/summer/study.py) is for calibration and reuse. It takes a dict of local paths named alley, crossing, train, river, wave and optionally idle plus a maps directory. It includes no film-specific images, audio or maps. Its masks and profile crop are specific to the old drawings. Recalibrate landmarks on new art. Use `assets/pencil/hybrid/check.cjs` and `check-depth.cjs` with Node to test the original performance geometry.

Supply `scene.isolate(id, t, pose)` for each moving drawn actor or prop. Return an RGB uint8 crop on neutral paper with a fixed viewpoint. For secondary effects that use no pose track, inspect the isolated effect proof from Techniques and MotionChecks. Choose `pencil_test_at` inside active movement when needed. Inspect six frames, the five differences amplified 6×, and the longer playback. The test detects frozen samples. It cannot judge natural motion. Output `PencilTests.json` and the strips stay in P. Then run all normal motion, art, final and delivery checks.

Cache only invariant artwork, masks and local details. Keep wind, shadows, camera and timing live. Use Synth-6K B5 for long surface strips, inspect repeats and seams, and use MatSynth shading with complete real maps. Missing maps use procedural grain in the summer study. Label this accurately. Fixed-layer caching alone does not imply execution of Nanolize.

## Sprite when needed

Set `pencil_method` to `sprite`. Supply a `sheets` brief for each action key such as `girl-run` with the pose grid. Import supplied sheets through reuse or use the same still queue. Use `videoart.cels.split` and `align` with measured pivots. Exterior flood fill keeps white enclosed shoe and eye details. Frames with an alpha channel can use their own mask.

```sh
python "$S/scripts/pencil_sprites.py" "$P" girl-run --grid 4 3 --suggest 8 --keep 0 3 6 9
```

Choose counts from the action. The suggestion preserves chronological direction and protected cells while reducing changes in silhouette area. Inspect the order and loop seam. Re-run with `--order` followed by chosen zero-based indices and `--review` followed by the actual contact observation. The cycle report records overlap (IoU), changed silhouette pixels (XOR) and repeated silhouettes. Check the artwork too. Use `videoart.cels.playback(sheet, report)` to load the reviewed order and return a function that takes phase in cycles. Place the cached tile at its centre pivot with `videoart.hybrid.over`. Keep the camera and secondary motion on their own 48 fps clock. Do not claim 48 unique poses for a held drawing.
