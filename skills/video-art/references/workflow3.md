# Workflow 3 · Production and independent review

This is the required path for new productions, including custom effects. S is the installed skill, P is a fresh project folder. Use Python 3.11+, numpy, Pillow, OpenCV, scipy, scikit-image, ffmpeg and ffprobe. Preserve the original files. For advice only, answer within scope.

## Intake and review authority

Input A uses the supplied pictures. Input B creates pictures from the story. Either can use Auto or Director. State the mode before production. Default to Auto unless the user asks to direct or approve stages. In Director, present all numbered stills, proposed actions and any discrepancies, then wait for explicit approval before coding animation. After the motion preview, show difficult crops at 1× and wait again before art and final. A one-off request to approve only stills must also be respected. In both modes the user chooses the final version. Silence, tool success and compliments about one detail are never approval.

## Auto coverage and recovery

Use [quality-first scheduling](planning-and-regression.md) for competing pilots and active physical layers. Within hard limits, protect the weakest realism or smoothness rating, then overall quality, before cost and time. Bind each scored option to a distinct local clip of the same window. Include the existing local method and a [Physika](physika.md) candidate per relevant cloth, incense, flame or liquid ID, or explain the absent alternative. Added traits preserve earlier suggestions. Resolve partial omissions by ID. Review each suggested probe and record the source or reason to skip in layer 8. For a complex lead or a close push-in, prefer [V10](flow-v10.md) over a shared Flow grid when external footage is permitted and no suitable take exists. Keep the same approvals and source checks.

Follow the [Chân Trời V2 checklist](ta-xua.md) even when the request only names a landscape. After Inventory.md and MotionPlan.json run `python S/scripts/techniques.py P --init` once. The agent resolves every shot and every visible moving human without asking the user to name tools. Inspect at delivery scale. Set clear and moving on each moving human, compare isolated takes with matching local profiles or MoCap and GNM when applicable. Include the reason for selection in source_review. Check code-only, offline and other user constraints first.

Review all six entries per shot in Techniques.json. Assign in-shot IDs or document a specific exclusion. Include two absolute probe times. Rebuild the inspection page after changes. The plan is required for method B, multi-shot projects or duration ≥15 seconds. Short older single-shot projects outside B can run without it. The renderer checks on/off contributions before encoding and the review gate rechecks the receipts. Verify motion at native size and speed as well. A difference alone does not prove correct art or library provenance.

After interruption, run `python S/scripts/techniques.py P` without --init to locate the next unfinished stage. Resume from files, honor Director approvals, repair missing or stale inputs, and run the actual gate. Never mark completion from a status line alone.

### Motion checks for both modes

Follow [motion control](motion-control.md) and [budgeting and regression](planning-and-regression.md). For multiple shots or at least 15 seconds, complete MotionChecks.json alongside Techniques.json. Use `techniques.py P --checks` once on a copy if only the technique sheet exists. Calibrate each burst before testing variants. When measured choices compete, generate the preparation queue before acquiring or processing assets and include it in plan review. Preflight checks the contracts. The encoded motion, art and final passes each require a matching proof report. For every manual risk, document what was visible in `manual` under the same key in each playback review. A failed or uncertain measurement blocks progression. Preserve all independent reviews and Director approvals. Recheck archived mistakes with agent_opt.py when changing these rules.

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

## Pencil within Auto and Director

[Pencil Hybrid](pencil-hybrid.md) is the default in Auto and Director. Follow its 14 steps for art preparation, still provenance, per-object tests and 48 fps delivery. Generate missing stills through Codex image_gen first, then Google Flow Images only on a documented technical or visual failure. Existing art may be reused. Pencil still acquisition comes before motion allocation. Apply the usual preparation budget to the remaining work.

Choose [Pencil](pencil.md) as a medium with any composition. When the user selects Pencil without a number, show [eight samples](pencil.jpg) and ask once which they want. Honour a specific choice or a delegated one-pass brief immediately. Record the actual pencil-1B style key or its equivalent in styles. Use [the Canvas adapter](pencil-engine.md) for 2D drawing inside the regular render.py stages. Driver pencil accepts reviewed project-local 2D landmarks with named joint groups. Measured GNM profiles still use their normal driver. Leave the two Director reviews intact. Unless the user explicitly requests compositing, keep people drawn, including clear moving leads. This takes precedence over the default plate route below.

## MotionPlan.json and sources

Extend the [actor contract](hue.md) and [timeline](timeline.md). Set workflow to 3, mode to auto or director, fps to an integer, size to e.g. 1920x1080, silent to a boolean. Add dependencies as relative file paths for other assets including sound. Each shot adds id, image (relative path), grid (nine distinct observations in reading order). Each moving human or animal adds kind, box matching the inventory, start and end in absolute seconds, probe as two different absolute times within the shot, source_review describing the observed motion and limits, and one driving source per interval. Read [the Hội An routing guide](hoi-an-motion.md) for footage, tracks and constrained motion. For plate use an empty sources list, relative motion_file and optional start_frame. Only rig-driven walks need phase files. Declare joint_groups for non-walking human NPZ actors and every visible additional chain. Use `visitor` for ordinary walking, adult/child/lamp for suitable measured signals, or a relative NPZ. Track time begins at start. Use rate in cycles per second for visitor, beats per second for adult/child or playback multiplier for other samples. Inspect the entire interval for holds and looping. Split compound actions or prepare one continuous combined track.

Check [Google GNM Body](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/README_BODY.md) V4 with 64 joints for humans. Check imports and actual joint solve before claiming a new capture. Animal points need species-specific inspection. Never fit human joints to them.

## Default for new films

Use [method B](composite-b.md) and set `"motion_policy": "B"`. Build the landscape in code. Isolate only clearly visible moving people from authorized takes. Retain still subjects in the background. Use local GNM or code for small or unclear performers. Check `python S/scripts/flow_grid.py route P` before any external action. Respect offline and code-only requests. For textured geometry see [Matsynth and camera](matsynth.md). Explicit legacy plans keep their original interpretation.

## Acquire only missing visible performances

Inventory and layer 8 --> estimate the visible size of each action at delivery scale --> look for matching local footage or measurements --> select only clearly visible, moving people who still need a take. Keep distant extras on local motion. Give every interacting person a separate ID, even when they share a panel. Use local methods for animals and effects.

Read the [Google Flow guide](google-flow.md) before preparing an external batch. In Director mode show the proposed mapping with the stills and honor the approval step before generating. The agent operates the Google Flow website through Computer Use when authorized. For independent supporting roles use one start image and one simultaneous grid prompt for one video output. Do not request one generation per person by default. Inspect actual credits and frame settings in the current interface. Respect local-only and code-only requirements.

Use `python S/scripts/flow_grid.py prepare P BATCH`, then `split P BATCH DOWNLOAD` after the browser download. Inspect every crop at 1× before using its pixels or measuring motion. Fill cells/review.json for each ID. Run `python S/scripts/flow_grid.py bind P BATCH P/next-plan.json` to prepare a new plan. Verify the changes and retain the previous plan before promoting the new one. Keep accepted cells. Retry only rejected roles in a fresh batch. Rebuild the inspection page. Preflight stays offline and rejects pending, altered and misassigned material. A matching file hash does not certify the performance.

Humans use capture_body.py VIDEO MODEL OUTPUT --end FRAME. For animals use animal_track.py VIDEO OUTPUT START END X1 Y1 X2 Y2 ... with visible source-pixel landmarks, end exclusive. Check tracking against footage and split at occlusions. These are image tracks, not inferred bones. Do not approve a gait from head motion alone.

## Local edits and reused plates

For both modes follow [shot compositing](compositing.md) before scheduling. Reuse approved layers. Provide aligned canvas masks for edge checks and a frozen reference for protected edits. Include measured incremental costs and reviewed pilots. Check `WorkPlan.json`, then inspect decoded results in `final.render.json`. Keep all existing effect and actor probes active.

## Independent gates

Use the host's subagent feature explicitly at plan and final. Spawn a fresh, lower-tier visual model such as gpt-6.1-terra at low effort when available, without the author's conclusions. Give it read-only access to the material and criteria. If unavailable, report the blocked independent review. Never impersonate a second reviewer. Require evidence per shot, ID and time, severity and uncertainty. It must inspect imagery and assess story, coverage, lighting, anatomy, cadence, direction, contacts and sound as applicable. Instruct it to flag insufficient evidence. The main agent assesses each criticism against the film, records the decision, fixes confirmed issues and requests fresh review for affected outputs. No reviewer can approve for a user.

Build the inspection page. Run preflight.py P --stage motion, then art and final for their respective stages, including custom renderers. Resolve unexplained shared takes, missing dependencies and stale inputs. Execute `python S/scripts/render.py P P/motion.mp4 --seconds D --stage motion` to obtain the plan hash before rendering. The first run without plan.review.json stops here. Use project-local scene.py with frame(t, poses), including empty casts. poses maps active IDs to track samples. Apply them directly. Probe changes one rig or a shared footage layer at fixed time. Each production probe must affect at least two pixels by more than two RGB levels within its box. Inspect these regions individually in the encoded shot. An unchanged actor region blocks rendering. Use deterministic output. Repeat with separate art and final output names, --stage art and --stage final --fps FPS, adding --audio MIX as needed. Each stage writes STAGE.render.json. Changes to code, motion, media or declared dependencies invalidate reviews. The administrative fields render_ready and blockers alone can be cleared after review. A false render_ready or non-empty blockers stops final and delivery. Use silent=true only without sound cues for final. Declare the actual sound mix and all reused files in dependencies. Use a new output path on retries. The explicit --legacy switch is for old projects only. Bundled demo and lake are fixtures.

Write STAGE.review.json for plan, motion, art and final. Use sha256 from the plan printout or matching render receipt, verdict pass only after issues are resolved, assessment, response, and objects mapping every ID to observations. For plan and final include independent true, agent_id, primary_model, reviewer_model from the actual separate run. Plan adds layers with twelve distinct evaluations. Other stages add speed 1 and shots in order, each with at (absolute seconds) and finding. Director adds approved true and user_reply quoting actual approval for plan and motion. Never prefill approval. Final adds video_analysis with observations, analysis_id for the actual Video Analysis run/report, and naturalness with findings. Use Video Understanding on the encoded film and inspect hard moments across neighbouring frames. Record limitations. Still samples alone cannot certify 1× playback.

Measure picture and sound in Observed.json as described in timeline.md. Run screen.py P to decode at real-time pace and bind frame hashes, then review_gate.py P before delivery. Only deliver after a successful run creates Delivery.json for this exact film. Recheck after edits. These scripts check evidence consistency, not truth of statements, taste, reviewer identity or whether someone watched. Never send a draft as final. When the user accepts the film, follow [after approval](after-approval.md). Publication and cleanup need separate instructions.

## Visual inspection before approval
Generate [Doi-chieu.html](inspection.md), check freshness and test the local page before handing off any inventory or plan.
