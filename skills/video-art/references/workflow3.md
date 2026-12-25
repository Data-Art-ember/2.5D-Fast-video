# Workflow 3 · Production and independent review

This is the required path for new productions, including custom effects. S is the installed skill, P is a fresh project folder. Use Python 3.11+, numpy, Pillow, OpenCV, scipy, scikit-image, ffmpeg and ffprobe. Preserve the original files. For advice only, answer within scope.

## Intake and review authority

Input A uses the supplied pictures. Input B creates pictures from the story. Either can use Auto or Director. State the mode before production. Default to Auto unless the user asks to direct or approve stages. In Director, present all numbered stills, proposed actions and any discrepancies, then wait for explicit approval before coding animation. After the motion preview, show difficult crops at 1× and wait again before art and final. A one-off request to approve only stills must also be respected. In both modes the user chooses the final version. Silence, tool success and compliments about one detail are never approval.

## Open-ended inventory and visual review

Create ArtDirection.md and Prompt.md at intake. Open the style examples and every actual plate. After selecting stills create Inventory.md before choosing motion libraries. Scan a 3×3 grid, edges, occlusions and the output crop. Inventory rows use literal pipes, no pipes inside fields. IDs must be unique across shots. Use a shared continuity key in timeline.bank for recurring characters. Only moving humans and animals use the reserved tags human and animal. Any other subject or intentionally fixed element uses a descriptive tag of your choice. Explain why fixed. Never hide individual people in a crowd label. Use normalised left,top,right,bottom enclosing the subject at the probe time.

| ID | Shot | Kind | Box | Visible evidence, anchor and occlusion |
| --- | --- | --- | --- | --- |
| A01 | A | human | 0.3,0.4,0.6,0.95 | Traveller on bridge, shoes against third tile, bag behind elbow |
| A02 | A | stone | 0,0.7,1,1 | Fixed bridge, third tile is the foot contact reference |

Use the [12 layers](prompt-studio.md) in order with headings from `## 1 Intent` to `## 12 Review`. In layer 8 (Prompt B) write exactly one row per inventory ID, including fixed objects. Fields require specific content. Include trajectory, seconds, force, delay and observable tests. The reviewer compares the actual image to both tables and reports omissions, contradictions and weak layers.

| ID | Contact or anchor | Action and physical response | Timing and pauses | Visible test |
| --- | --- | --- | --- | --- |
| A01 | Right shoe on third tile | Transfer weight then raise camera toward gate | Plant at 0.8s, lift 1.1–2s | No sole slip or detached grip |
| A02 | Both bridge abutments | Static masonry supports the traveller | Fixed through the entire shot | Tile stays aligned after camera compensation |

## MotionPlan.json and sources

Extend the [actor contract](hue.md) and [timeline](timeline.md). Set workflow to 3, mode to auto or director, fps to an integer, size to e.g. 1920x1080, silent to a boolean. Add dependencies as relative file paths for other assets including sound. Each shot adds id, image (relative path), grid (nine distinct observations in reading order). Each moving human or animal adds kind, box matching the inventory, start and end in absolute seconds, probe as two different absolute times within the shot, source_review describing the observed motion and limits, and one driving track in sources. Keep walking cadence intervals. Use `visitor` for ordinary walking, adult/child/lamp for suitable measured signals, or a relative NPZ. Track time begins at start. Use rate in cycles per second for visitor, beats per second for adult/child or playback multiplier for other samples. Inspect the entire interval for holds and looping. Split compound actions or prepare one continuous combined track.

Check [Google GNM Body](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/README_BODY.md) V4 with 64 joints for humans. Check imports and actual joint solve before claiming a new capture. Animal points need species-specific inspection. Never fit human joints to them.

When an exact motion is missing, set sources to [] and sana_prompt to a generic English action with camera, speed, full visible limbs, ground and contact. Run `python S/scripts/sana.py P` with gradio_client installed. Preflight also requests the missing reference. This sends only the generic text to the [SANA Space](https://huggingface.co/spaces/Efficient-Large-Model/SANA-Video-2.5). No personal details, images, private paths or music. Respect explicit local-only requests and report that the external step is blocked. A missing prompt, quota error, rejected output or unavailable service blocks this route. Never silently substitute a hand-authored gait. The first successful download stops for review and extraction. Inspect the silent clip at speed and in crops. Count contacts, reject wrong actions and refine the prompt. This footage is synthetic. Keep sana_prompt and copy reference_sha256 from .sana/<key>/result.json field sha256. Set sources to the extracted NPZ.

Humans use capture_body.py VIDEO MODEL OUTPUT --end FRAME. For animals use animal_track.py VIDEO OUTPUT START END X1 Y1 X2 Y2 ... with visible source-pixel landmarks, end exclusive. Check tracking against footage and split at occlusions. These are image tracks, not inferred bones. Do not approve a gait from head motion alone.

## Independent gates

Use the host's subagent feature explicitly at plan and final. Spawn a fresh, lower-tier visual model such as gpt-6.1-terra at low effort when available, without the author's conclusions. Give it read-only access to the material and criteria. If unavailable, report the blocked independent review. Never impersonate a second reviewer. Require evidence per shot, ID and time, severity and uncertainty. It must inspect imagery and assess story, coverage, lighting, anatomy, cadence, direction, contacts and sound as applicable. Instruct it to flag insufficient evidence. The main agent assesses each criticism against the film, records the decision, fixes confirmed issues and requests fresh review for affected outputs. No reviewer can approve for a user.

Run preflight.py P. Execute `python S/scripts/render.py P P/motion.mp4 --seconds D --stage motion` to obtain the plan hash before rendering. The first run without plan.review.json stops here. Use project-local scene.py with frame(t, poses), including empty casts. poses maps active IDs to track samples. Apply them directly. Probe replaces only one actor's sample while holding time fixed. An unchanged actor region blocks rendering. Use deterministic output. Repeat with separate art and final output names, --stage art and --stage final --fps FPS, adding --audio MIX as needed. Each stage writes STAGE.render.json. Changed inputs invalidate reviews. Use a new output path on retries. The explicit --legacy switch is for old projects only. Bundled demo and lake are fixtures.

Write STAGE.review.json for plan, motion, art and final. Use sha256 from the plan printout or matching render receipt, verdict pass only after issues are resolved, assessment, response, and objects mapping every ID to observations. For plan and final include independent true, agent_id, primary_model, reviewer_model from the actual separate run. Plan adds layers with twelve distinct evaluations. Other stages add speed 1 and shots in order, each with at (absolute seconds) and finding. Director adds approved true and user_reply quoting actual approval for plan and motion. Never prefill approval. Final adds video_analysis with observations, analysis_id for the actual Video Analysis run/report, and naturalness with findings. Use Video Understanding on the encoded film and inspect hard moments across neighbouring frames. Record limitations. Still samples alone cannot certify 1× playback.

Measure picture and sound in Observed.json as described in timeline.md. Run screen.py P to decode at real-time pace and bind frame hashes, then review_gate.py P before delivery. Only deliver after a successful run creates Delivery.json for this exact film. Recheck after edits. These scripts check evidence consistency, not truth of statements, taste, reviewer identity or whether someone watched. Never send a draft as final. When the user accepts the film, follow [after approval](after-approval.md). Publication and cleanup need separate instructions.
