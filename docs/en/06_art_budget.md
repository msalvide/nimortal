# 06 — Art budget for the low-poly redesign

Language: **English** · [Index](README.md)

Decision of 2026-12-08 (Task 5): the visual elements are redesigned as low-poly, keeping the story. Reference phone: Samsung Galaxy A11 (Adreno 506, 32-bit Android), Compatibility renderer. Target: steady 30 fps (≤ 33 ms per frame).

## Why these limits (measured on the A11, 2026-12-08)

The current scene takes 417 ms per frame. The cost is mostly **per pixel**: drawing the 3D at half resolution saves 240 ms; the mountain (0.26 M triangles, large on screen) costs ≈ 145 ms, the Guardian (1.8 M triangles, small on screen) ≈ 30 ms. Two of the three lights plus the shadows cost ≈ 225 ms. The 34 vessels (4,352 triangles each), without fire and shadows, run at the 60 fps cap. Full table: `TASKS.md`, Task 5.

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
| Vessel | current 4,352 triangles is fine; fewer is welcome | 34 copies |
| Textures | 1024 × 1024 max; 512 for small objects; one texture set (atlas) per object if possible | memory, start-up, APK size |
| 3D resolution | 100 %; 75 % available as a fallback (`scaling_3d_scale`) | hardly visible on a phone |

## How each new asset is checked

1. Export it from Blender as `.glb` and reference it from the scene (do not paste meshes into `.tscn` files: text scenes are huge and slow to load).
2. Put it in `main.tscn`, build the perf probe (`app/tests/perf_probe/`, preset "Android perf probe - Compatibility") and run it on the A11.
3. Acceptance: the full scene keeps **≥ 45 fps in the probe** (margin over the 30 fps target for effects, UI and animation).
