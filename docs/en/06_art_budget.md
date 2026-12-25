# 06 — Art budget for the low-poly redesign

Language: **English** · [Español](../es/06_art_budget.md) · [Index](README.md)

Decision of 2026-12-08 (Task 5): the visual elements are redesigned as low-poly, keeping the story. Reference phone: Samsung Galaxy A11 (Adreno 506, 32-bit Android), Compatibility renderer. Target: steady 30 fps (≤ 33 ms per frame).

## Why these limits (measured on the A11, 2026-12-08)

The dense scene took 417 ms per frame. The cost was mostly **per pixel**: drawing the 3D at half resolution saved 240 ms; the mountain (0.26 M triangles, large on screen) cost ≈ 145 ms, the Guardian (1.8 M triangles, small on screen) ≈ 30 ms. Two of the three lights plus the shadows cost ≈ 225 ms. The 34 vessels (4,352 triangles each), without fire and shadows, ran at the 60 fps cap. Full table: `TASKS.md`, Task 5.

## Rules

| Item | Budget | Why |
|---|---|---|
| Real-time lights | **1 directional light at most**, or none | each light adds work for every pixel |
| Real-time shadows | **none** | shadows ≈ 175 ms; bake them instead |
| Lighting | baked: Godot `LightmapGI` (needs UV2 on static meshes) or painted into textures / vertex colours in Blender | almost free at run time; also gives control of the darkness around the door glow |
| Materials on large surfaces (mountain, floor, walls, temple) | one simple material: base colour texture (lighting baked in), or unshaded; no normal/roughness maps | surfaces covering much of the screen dominate the cost |
| Transparent surfaces | only the fire and the door glow; small screen area | transparency is drawn on top of what is behind it |
| Fire | shader fire (`quadMeshShader.gdshader`), one quad per vessel | particles cost ≈ 95 ms and look bad on the phone |
| Whole scene | ≈ 150 k triangles in view as a ceiling (≈ 50 k without the vessels) | start-up time and APK size; the vessels alone are ≈ 150 k |
| Guardian | ≈ 10–20 k triangles; facial expression readable in the close-up (texture + shape keys or bones) | small on screen except in the close-up |
| Temple, mountain | ≈ 5–15 k triangles each; doors and glow can be boxes | silhouettes only |
| Vessel | 4,352 triangles is fine; fewer is welcome | 34 copies |
| Textures | 1024 × 1024 max; 512 for small objects; one texture set (atlas) per object if possible | memory, start-up, APK size |
| 3D resolution | 100 %; 75 % available as a fallback (`scaling_3d_scale`); 75 % in use since Task 16 | hardly visible on a phone |

## How each new asset is checked

1. Export it from Blender and put it in `main.tscn`. Prefer a `.glb` referenced by the scene. If the mesh is embedded in a `.tscn`, keep the object low-poly: the dense text scenes of 2026-12-05 were huge and slow to load.
2. Build the perf probe (`app/tests/perf_probe/`, preset "Android perf probe") and run it on the A11.
3. Acceptance: the full scene keeps **≥ 45 fps in the probe** (margin over the 30 fps target for effects, UI and animation).

## Result (2026-12-17)

The owner's redesign (no lights, baked unshaded textures, low-poly scenery) and the low-poly Guardian (Task 9) were checked against this budget. [Code] [Test]

| Item | Budget | Actual | Within budget |
|---|---|---|---|
| Lights / shadows | ≤ 1 / none | 0 / none | yes |
| Lighting | baked | painted into the textures in Blender; all materials unshaded | yes |
| Large surfaces | simple material | unshaded, one texture each (the cliff is one low-poly card, Task 16) | yes |
| Transparent surfaces | fire and door glow | fire quads (hidden when out); the glow is opaque | yes |
| Whole scene | ≈ 150 k (≈ 50 k without vessels) | ≈ 111 k (≈ 37 k without vessels) | yes |
| Guardian | ≈ 10–20 k | head 20,000 + helmet 6,320 + neck dress 6,100 = 32,420 | head yes; whole Guardian above (accepted: 60 fps in the close-up) |
| Temple, mountain | ≈ 5–15 k each | temple 329 (+ 2 doors × 12), cliff card 3,584 (Task 16) | yes |
| Vessel | ≤ 4,352 | 2,176 | yes |
| 3D textures | ≤ 1024²; 512² for small objects | 512²–1024²; the vessel uses 1024²; the cliff card 2048² (Task 16: at 1024² its edges looked saw-toothed through the zoomed camera) | almost (cliff above, accepted by the owner; vessel could be 512²) |
| UI textures | (not covered by this budget) | 2048² sources, imported at 256² (Task 13) | see document 05, B26 |

Perf probe on the A11 (2026-12-17): every configuration at the 60 fps cap. The full scene ran at 58.6 fps with a worst frame of 19 ms. The Guardian close-up with its animation ran at 59.8 fps, with one frame of 40 ms. Acceptance (≥ 45 fps) met with a wide margin. Cold start ≈ 5.4 s, debug APK 78 MB (document 04 §9). [Test]

Perf probe on the A11 (2026-12-19, Task 16: carved temple, cliff card, zoomed camera, 3D at 75 %): full scene 47.3 fps; Guardian close-up 60. Below the 60 fps cap but accepted by the owner after seeing it on the phone; at 100 % the full scene ran at 37.1 fps. [Test]

Final scene on the A11 (2026-12-25, Task 24): about 48,400 triangles, no lights, three pictures of 2048 × 1024 (above the 1024² texture limit; accepted because each one covers the whole screen), one additive rectangle and 700 small sparkles: 60 fps, with 51 and 53 in the first two seconds. [Test]
