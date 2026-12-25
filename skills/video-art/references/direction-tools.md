# Eight experimental Python helpers

Import from videoart after placing scripts on the Python path. Use image pixels with y down, seconds, radians, RGB uint8 and masks in [0,1]. These are building blocks. The artist supplies identity, silhouettes, masks, timing and projection. Test on a crop before use.

| Call | Use and limits |
|---|---|
| acting.tool(pivot, angle, [grip1, grip2, tip]) | Signed distances along a rigid bar. Use acting.reach(shoulder, grip, upper, lower, bend=1) for each elbow, bend ±1. Move the body if unreachable. |
| quadruped.walk(cycle, origin, stride, length, lift) | Ground center and hoof coordinates for a side-on walk on level ground. Cycle is continuous distance divided by stride. Add anatomy, weight shift, neck, load and terrain separately. No gallop. |
| cloth.panel(top, height, time, wind) | Grid pinned to an array of top edge points. Supply a continuous signed wind function including pre-roll. Use the grid to draw folds, check self-intersection. No collision solver. |
| rope.line(start, end, length) | Fixed-length sampled bowed line for mostly horizontal spans. Solve both attachments every frame. No dynamic tension or gravity solver. |
| fire.intensity(t), fire.glow(rgb, mask, t), fire.embers(t, origin, height, wind) | Shared flicker, masked light and x,y,opacity samples. Wind in pixels/s. Paint flame contours and occlusion separately. |
| weather.fall(t, size, count, kind, wind) | Width and height pair. Returns x,y,scale samples for rain, snow or dust. Clip to depth masks and handle wrapping before drawing trails. |
| grade = painterly.fit(rgb, alpha, swatch, strength) | Transfer color statistics from a matching material patch. Fit once on the neutral pose. Call grade(frame, frame_alpha) per frame. Reserve match for stills. Composite with the original alpha. Does not invent brush strokes. |
| sequence.tracks(frame, lengths, overlap) | Integer frame counts. Render each returned shot at its local frame and blend with returned weights in linear light. Align audio separately. Total frames equal sum of lengths minus overlap times number of joins. |

Example for a side view, after measuring the shot. The hand moves with the body. Compute the lead after the animal's head has been posed.

```python
from videoart import acting, quadruped, rope, sequence
center, hooves = quadruped.walk(1.25, (50, 150), 32, 45, 6)
halter = (center[0]+36, center[1]-48)
hand = (168, 95)
elbow = acting.reach((192, 80), hand, 19, 17, bend=-1)
lead = rope.line(halter, hand, 49)
layers = sequence.tracks(174, [180]*5+[168], 12)
```

Run python tests/test_direction.py from the skill folder. Geometry tests do not certify artistic quality.
