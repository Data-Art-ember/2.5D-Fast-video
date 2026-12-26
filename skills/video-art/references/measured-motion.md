# Motion from a measured performance

## Local solve for a small performer in a wide shot

Use the pose environment for tracking. For offline jobs set `"offline": true` at the root of MotionPlan.json. Pass an existing trusted Body V4 file explicitly to avoid remote model lookup. The capture command reads the paths you give it, not the project flags.

```sh
python S/scripts/capture_body.py walk.mp4 pose.task walk.npz --gnm-model gnm_body.npz --crop 0.34 0.51 --vertical 0.45 0.93 --end 40 --stride 1
```

Measure left, right, top and bottom over the entire take. These normalized bounds are examples. Keep the whole moving chain and exclude the other actor. A horizontal strip alone can leave the person too small. If a pose is missing, inspect that frame and recrop in two dimensions before changing sources. Do not fill a gap by compressing time. If the original frames lack detail, switch sources and record the limitation. The output saves the original video digest, both crop ranges and model digests when explicitly supplied. Validate the identity of the performer and the detected phase in several frames. A visible joint response is insufficient to verify planted feet.

Read before planning an articulated actor or a held prop. Apply to background walkers as well as principals. Keep a matching source video and its contact shadows if the shot already works. Name the source of visible pixels. A diagnostic solve alone does not count as GNM animation.

## 1. Fit both sides in three dimensions

Use scripts/capture_body.py with the action-specific source and the Pose Landmarker asset. Keep the returned time, world, xyz, legs and solver fields together. body_track now calls retarget with GNM Body V4. Replay old V8 experiments with legacy=True only when explicitly needed. World landmarks give directions relative to the hips. Supply measured translation for travel in metres. If a side is hidden, recapture, trim or report which joints are inferred. The 64 outputs include unobserved fingers and face joints inherited from the skeleton.

Fit the hip frame and spine before elbows, knees and ankles. Do not copy one leg to the other. When retiming a measured cycle, supply parents=model.joint_parent_indices to periodic and compare the seam and bone lengths with the unfiltered take. Use a closed cycle only for a verified repeating action. Use the original timeline for one-off actions.

## 2. One time for the entire performer

Use pose_input.draw or pass the whole interpolated pose from pose_input.sample to your renderer. Do not sample rounded frames per limb. Use videoart.kinematics.project after the actor's root placement, with yaw in radians and depth toward the lens. Keep the same projection for both feet, grips, held objects and shadows. For a walk with measured ground contacts, planted_path can estimate horizontal travel. Give right and left support weights for every frame. Check transitions and heel lifts in the footage. Use an observed path for steps or flight phases. Never add the same travel twice.

New measured tracks fail preflight for missing tail samples or a frozen walking chain. Export a final bracketing sample if rate conversion needs it. A valid endpoint does not certify the timing between samples.

## 3. Prove the final picture uses the data

Declare joint_groups on each custom actor for each visible chain. For rowing use this mapping.

```json
{"joint_groups":{"right_arm":[9,10,11],"left_arm":[33,34,35],"torso":[3,5]}}
```

All walking human XYZ tracks, including older ones missing metadata, use independent checks for 56–58 and 60–62 by default. The two leg checks remain enabled when supplying extra groups. Choose two probe times with different limb poses. Run pose_input.probe with production=True on the actual compositor including props. A custom preview must call it too. Keep camera and time fixed. Substitute just one group and check the actor region. For important actions compare multiple phases and inspect the rendered crop at 1×. A changed pixel can come from a shadow. Inspect the hand contact, toe slide, turn and silhouette before accepting.

For two oars, infer the cycle from the projected shoulder, elbow and wrist on each side. Anchor each shaft at its own rowlock. Draw the far shaft behind the hull, the near shaft under the gripping hand. The blade closes an oval in projection. The handle does not spin through a full turn. The blade darkens and makes a wake only at immersion. Give each boat a distinct pace and offset. Check all contacts and the visible waterline on the encoded file.

Report separate counts for measured clips, retimed actors and manual constraints. Compare the same time windows at native speed and document any static regions. Never report an inferred percentage of GNM usage.
