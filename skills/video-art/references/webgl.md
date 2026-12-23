# Three.js and WebGL 2 · optional renderer

Load the ES module [index.mjs](../scripts/videoart/webgl/index.mjs) from a browser project. Pass a local Three.js namespace as T. Tested with r170. Three.js is a separate MIT dependency. Keep its licence when bundling. CPU projects can ignore this path.

Use a local HTTP server rooted at the skill directory. In a module on that server, import Three.js from a local copy and call the [synthetic scene](../assets/webgl/scene.mjs). Render t in [0,8] or step by frame / fps. The example needs no photographs. A browser still needs WebGL 2.

```js
import * as T from './three.module.js'
import {demo} from './assets/webgl/scene.mjs'
const draw = demo(T, document.querySelector('canvas'), 960, 540)
draw(2.5)
```

- river(points, tilt) takes an ordered array of [x, y, hullLength] in source pixels, top left origin. Supply a separate path for each direction. Arc length accounts for scale and vertical foreshortening. Add offscreen lead-in for the wake. Avoid repeated control points. Inspect spline overshoot and bank clearance.
- voyage(path, {seconds,start,phase,rate,pace,rest,scale,hz}) caches motion at 90 Hz by default. Start is distance along the path in reference hull lengths. Rate is radians per second, pace scales travel, rest is a local slowdown in seconds. Use different values and paths for each craft. Inspect at(t).inside and hits. Check collisions in the host scene.
- rowboatRig(T).boat(style,{passengers,colors}) accepts 0–2 passengers and an optional palette of six colors. place(group,track.at(t),{height,reflection}) sets pose and projection. Use an orthographic camera matching the scene height. Geometry is stylized, intended for distant views.
- wakes(context,track,t,{drift}) draws into a cleared transparent canvas, with drift in pixels per second. Keep world contact points fixed with drift zero. Mark the canvas texture for update after drawing all craft. reflectionPass renders only the mirrored objects on a transparent target.
- surface(T,{photo,mask,wake,mirror,width,height,wind,waves}) returns a full-screen shader material. Use a clean photo in sRGB and a linear mask with red sky, green water, blue sky motion weight fading to zero near ridges. Wind is UV-axis pixels/second. Set uniforms.time.value in seconds. Use identical framing for reflection, wake and surface. This is a screen-space approximation.
- wingMotion(keys,{lag,offset,sideDelay}) uses [start,duration,gain] beats in seconds. Leave gaps to glide. egretRig(T,{beats,flight,landing,delay,scale}) returns root and pose(t). The flight callback supplies {x,y,height,z,bank} in scene coordinates with y up. Include height zero and a smooth stop at landing. Change timings, shadowVector and pose for the species.
- glide(T,renderer,{width,height,depth,travel,seconds}) takes positive camera distance depth(x,y) for normalized top-left coordinates and travel(progress) returning [x,y,z]. Render the composite to target, then call show(t). Keep travel small, check borders and dispose after the shot. A depth mesh cannot reconstruct hidden surfaces.

Test in Node with node tests/webgl.mjs. Also test actual rendering in the browser at two aspect ratios. Compare frames at t1, t2, t1. Run the approved CPU path if GPU support is missing. Inspect motion and projected contact at normal speed before delivery.
