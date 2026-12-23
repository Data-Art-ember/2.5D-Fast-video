# Optional GPU rendering

Keep a CPU reference. Add moderngl to the project environment only for these passes. Use a dedicated OpenGL 3.3 context per worker, created after worker startup and reused across frames. Avoid top-level GPU imports in CPU scenes. Fall back to CPU on missing drivers, software rendering, visual regressions or inconsistent savings. Test one worker first.

In Prompt.md specify the effect, critical motion interval and risks. Alternate warmed runs at identical times. Include transfers, compositing and encoding when measuring delivery. Compare consecutive frames, silhouettes, flicker, shadows and uncovered areas. Use CPU for exact reproduction. Keep all time-dependent motion independent of the renderer.

Choose only the passes you need. Images use contiguous uint8 RGB arrays.

```python
import moderngl
from videoart.gpu import Light
from videoart.gpu_mesh import Mesh
from videoart.gpu_strokes import Grass

ctx = moderngl.create_standalone_context()
lamp = Light(base_rgb, shade.shape, ctx)
mesh = Mesh(ctx, (w,h), (W,H), (cols,rows))
field = Grass((roi.shape[1],roi.shape[0]), ctx)
```

- For a fixed plate call lamp.apply(np.stack([shade, scatter, bounce], 2)) each frame. Supply equally sized float32 fields, optionally at lower resolution. The cave shader includes warm reflected light proportional to the base luminance per channel. Check grading when adapting other lighting models.
- For a depth-driven inverse projection call mesh.draw(rgb, dx, dy). Use float32 displacement grids of shape (rows,cols) at output cell centers. Subtract (x*w/W,y*h/H) from the corresponding source pixel coordinates before downsampling. Triangles interpolate these offsets. Keep samples within the available background and inspect borders. The mesh cannot reconstruct hidden surfaces.
- For repeated strokes use a,b = grain.geometry(t) and field.draw(roi, [(a,(185,149,22),1),(b,(248,195,45),2)], opacity=.75). Each group uses N×K×2 local coordinates with K ≥ 2. Add groups for leaves or seed details. Keep the same wind simulation. Edge smoothing differs from OpenCV.
