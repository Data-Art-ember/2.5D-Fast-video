# Seven royal tombs · V12

One traveller, seven locations, 60 seconds. Keep the subject's scale, direction of attention and props consistent. Measure height against the encoded frame after camera movement. Here the lead was about 8–11% at mid-shot. Treat this as a starting point for wide heritage scenes. Adapt to seated poses and perspective. Name the location quietly in a corner.

## Direct the action before solving the pose

- Give each visitor a track, a ground path, a facing direction and a visible reason to stop. Check even the smallest person. Use separate offsets, speeds, strides and costumes. A distant figure still needs a planted foot and opposing arm swing.
- Photographing a building starts with settling the feet. Aim the lens at the actual entrance. Raise, pause, release, lower and look at the display. Check hand contact during the entire gesture.
- For stairs, mark each tread. Anchor the planted shoe, transfer weight, lift the other knee and clear the edge. Count contacts before the head turns. Five rises precede the final upward look in this film.
- Protect trunks and architecture. Isolate leaf tips before deforming them. If the mask fails, lock geometry and vary light only. Feather water boundaries and inspect the reconstructed shoreline as the actor moves away.

## Reuse the captured walk

From scripts on the Python path, call once per shared track.

```python
from videoart.visitors import visitor_cycle
from videoart.wet_foliage import leaf_drips

walk = visitor_cycle()
drops = leaf_drips([(120, 40, 310), (155, 95, 306)], duration=10, seed=712)
pose = walk(distance=15, stride=28, height=56, offset=.32)
visible = list(drops(1.8))
```

Distance and stride use the same ground units before camera projection. One stride is two steps. Set a different offset in cycles for each walker. Use the six signed channels for paired limb differences and shoulder motion, and torso_px for hip and lean offsets. Pin the stance foot to the ground path. These curves guide a drawn figure. They do not reconstruct a complete 3D mesh or replace a new capture for climbing or carrying.

Each tip is (x, y, water surface y) in source pixels. Remove painted beads before drawing dynamic highlights. Grow the bead, follow the accelerating drop, then draw the returned (radius, opacity) rings as shallow ellipses at the impact point. Clip to open water. Use the same seed for diagnostics and film.

## Review

Check full speed and stabilised crops. Look for skating, a frozen hand, synchronized walkers, highlights left behind, ripples before impact and rectangular seams. Compare early, middle and late frames. Preserve the original audio. For a motion slider render both views from the same timeline and camera transform.
