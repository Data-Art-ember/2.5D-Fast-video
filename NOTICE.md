# Credits and scope

The code, skill instructions and field notes in this repository are released under the [MIT License](LICENSE). The films and artwork in `docs/media`, `docs/stills`, `docs/studies`, `docs/previews`, `docs/fansipan`, `docs/boards` and `docs/drawings` are outside that licence, as are the photographs used to make them.

## Pencil studies

The project owner has authorised the inclusion of 15 Antigravity reference illustrations in `skills/video-art/assets/styles`, their contact sheet and the web copies in `docs/pencil`. They are visual references with separate rights, outside the MIT code licence. The same applies to film stills in `docs/frames`.

## Films

| Film | Source pictures |
|---|---|
| Bơi giữa trời · Swimming in the Sky | V2. Pencil animation in code, with an original score generated using Sound and project sound effects. Vietnamese and English end titles. The interactive comparisons include the earlier cut. |
| Đường về mùa hè · The Road to Summer | V2, Hẻm nhỏ. Original artwork, staging and soundtrack from the owner's Antigravity project. Pencil Hybrid character animation, with a walk adapted from [Anime Pilot](skills/video-art/assets/pencil/hybrid/LICENSE-anime-pilot.txt). Vietnamese and English end titles. The walking diagram uses the production joint coordinates. |
| Tà Xùa · A Ridge Above the Clouds | Chân Trời V2. Seven landscapes with wide extensions, animated layers and composited performances. |
| A Day in Hội An | V18. Project artwork and performances. The soundtrack “Xin chào Việt Nam” is included with permission for this gallery. Separate permission is required for reuse. |
| Fansipan · A Morning Above the Clouds | Seven illustrated scenes, composited performances and an original instrumental score. The 90-second making-of has separate English and Vietnamese editions. |
| Seven Royal Tombs of Huế | Seven illustrated sites, simulated camera and crowds. Motion studies show selected parts of the animation. |
| Huế in the Rain V8 | AI-assisted scenes animated with code. Motion studies visualize selected signals at illustrative scales. Original instrumental inspired by Huế court music and rain ambience generated with Sound. |
| Vietnam in Verse V6 | Six AI-assisted paintings, animated with code. The slider shows temporal changes. Joint diagrams illustrate selected signals, with proportions and amplitude adjusted for legibility. [Motion sources and licences](skills/video-art/assets/motion/README.md). Original music and rain generated for this film with Sound. |
| Tràng An V5 | Photo supplied by the project owner. Photographer unidentified. Boats, birds, water and camera motion are simulated. Audio synthesized in code. The main comparison uses the V5 timeline. Close-ups reframe the same simulation. |
| The Golden Bridge | A painting made with AI from a photo supplied by the project owner. Its photographer has not been identified. |
| Hoàn Kiếm Lake | One photo supplied by the project owner. Its photographer has not been identified. |
| Sơn Đoòng Cave | The cave interior was supplied by the project owner. Its photographer has not been identified. The view outside adapts [Phong Nha en drone](https://commons.wikimedia.org/wiki/File:Phong_Nha_en_drone.jpg) by Preparetavalise.com, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The picture was cropped, recoloured and animated, and swallows were added. |
| Rice Terraces | One photo supplied by the project owner, extended with AI. Its photographer has not been identified. |

The adapted parts of the Sơn Đoòng film are shared under CC BY-SA 4.0. If you own one of the photographs, please open an issue. We will add credit or remove the film.

The films are simulations. The view outside Sơn Đoòng comes from the Phong Nha area and is not confirmed to be directly above the cave.

## Drawings

The drawings in `docs/drawings` and the right-hand halves of the paired films for the first five films come from their animation code. Some are enlarged so the parts are visible, and wind lines are drawn to show the timing and strength used by the code. The gallery and technical notes take inspiration from [Codevember 2026](https://akella.github.io/codevember-2026/) and [Nest Explained](https://akella.github.io/codevember-2026/24/notes.html).

## Sound

The first five films use sound synthesised with code. Vietnam in Verse uses the original music and rain generated for the project with Sound.

## Fonts

[Newsreader](https://github.com/productiontype/Newsreader), [Phudu](https://github.com/duongtrtype/DTPhudu) and [Be Vietnam Pro](https://github.com/bettergui/BeVietnamPro) are under the SIL Open Font License. Their licences are in `docs/fonts`.

## Tools

Python, [NumPy](https://numpy.org), [OpenCV](https://opencv.org), [Pillow](https://python-pillow.org), [SciPy](https://scipy.org), [scikit-image](https://scikit-image.org) and [FFmpeg](https://ffmpeg.org) keep their own licences and are not bundled here. Blender is a trademark of the Blender Foundation, which has no connection with this project.

The optional WebGL renderer uses [Three.js](https://threejs.org/) under the MIT licence. Three.js is not bundled in the skill.

## Optional cloud texture

[cloud_b5.frag](skills/video-art/assets/materials/cloud_b5.frag) adapts the B5 triangular blend from [Synth-6K](https://github.com/IanCadle/synth-6k/blob/c3bd764e9b9a18cf568a855a601a5259a0316e6a/shaders/s6k/s6k_runtime_living.slang), © 2026 Ian Cadle, [MIT](skills/video-art/assets/materials/LICENSE). It renders a single-channel detail texture with GLSL 3.30. The [CPU port](skills/video-art/scripts/videoart/synth6k.py) uses the same MIT-licensed blend for grayscale patterns and aligned Matsynth channels. The package includes no additional third-party texture maps or footage from Tà Xùa.

## Motion measurements
The numerical reference files in [assets/motion](skills/video-art/assets/motion/README.md) include provenance and changes. The shoulder and wrist traces in row.json are adapted from [Man on rowboat by Editor](https://commons.wikimedia.org/wiki/File:Man_on_rowboat.webm), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The traces retain that license. No original footage or Google model weights are included.

The 13 stills under skills/video-art/references/frames are visual examples extracted from the project films Huế V8 and Vietnam in Verse V6. They are excluded from the code licence. External artist studies are linked only. See skills/video-art/assets/motion/README.md for the sources of the derived joint signals.

## Pencil motion

The [walking samples and planar spring adaptation](skills/video-art/assets/pencil/hybrid/) derive from [Anime Pilot](https://github.com/andrewtdiz/anime-pilot/tree/acd77b1dc71295ae664a1c0c40779b85bf34cda2), copyright 2026 Andrew DiZenzo, under the [MIT licence](skills/video-art/assets/pencil/hybrid/LICENSE-anime-pilot.txt). The walking signal is sampled at 192 Hz, retimed and projected onto the local rig. The kit uses no Anime Pilot model, Three.js runtime or external character meshes. The summer study includes project code only. Supply your own stills, sound and optional material maps.
