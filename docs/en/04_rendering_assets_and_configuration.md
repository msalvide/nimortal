# 04 — Rendering, assets and configuration

Language: **English** · [Español](../es/04_rendering_assets_and_configuration.md) · [Index](README.md)

## 1. Rendering settings (`project.godot` → `[rendering]`)

| Key | Value | Meaning | Label |
|---|---|---|---|
| `renderer/rendering_method` | `gl_compatibility` | Compatibility renderer (OpenGL 3.3 on desktop, OpenGL ES 3 on Android), as the playbook recommends for low-end phones (Task 7). | [Code] |
| `renderer/rendering_method.mobile` | `gl_compatibility` | Needed: without it, phones would use the default `mobile` renderer. | [Code] |
| `textures/vram_compression/import_etc2_astc` | `true` | ETC2/ASTC texture compression, required for the Android export (Task 4). | [Code] |
| `anti_aliasing/quality/msaa_3d` | `2` | 4× MSAA for 3D (value 2 = 4×; the Task 7 notes say "2×" by mistake). No measurable cost on the A11. | [Code] [Test] |
| `scaling_3d/scale` | `0.75` | 3D drawn at 75 % resolution, scaled up (Task 16, owner 2026-12-19): main view on the A11 37.1 fps at 100 %, 47.6 fps at 75 %. The UI stays at full resolution. | [Code] [Test] |
| `lights_and_shadows/use_physical_light_units` | `true` | Has no visible effect now: there are no lights and all materials are unshaded. | [Code] / [Inferred] |
| `anti_aliasing/screen_space_roughness_limiter/*` | amount 4.0, limit 1.0 | Has no effect on unshaded materials. | [Code] / [Inferred] |
| `textures/default_filters/anisotropic_filtering_level` | `3` | 8× anisotropic filtering (helps the stairs texture seen at a low angle). | [Code] |
| `textures/canvas_textures/default_texture_filter` | `0` | Nearest filtering for 2D/UI textures (the 256² imported button images are drawn at 75–192 px). | [Code] |
| `textures/decals/filter`, `textures/light_projectors/filter` | `0` | Nearest (no decals or projectors are used). | [Code] |
| `textures/lossless_compression/force_png` | `true` | Lossless textures stored as PNG instead of WebP. | [Code] |

FXAA (`screen_space_aa`) was removed in Task 7: the Compatibility renderer does not support it and only logged a warning. [Code]

Display: 1280 × 720 base viewport, `stretch/mode = "viewport"`, aspect `expand`, landscape. Wider screens show more of the scene at the sides instead of black bars; the UI is anchored (exit top-right, the three action buttons in a column on the right, Task 16), and the cliff card covers 20:9 at every camera position (Tasks 13 and 16, B25). [Code] [Test]

## 2. Environment and lighting

- **No lights and no `WorldEnvironment`.** Every material in the game is unshaded (`shading_mode = 0`) and shows a texture in which the owner baked the lighting in Blender (redesign, 2026-12-17). This follows the art budget (document 06): on the reference phone, lights and real-time shadows were the largest per-pixel cost. [Code] [Test]
- The darkness of the temple entrance is a black unshaded quad (`mountainEntry`). The "source of eternal life" seen through the opening doors is a thin white unshaded quad (`entryLight`) in front of it. [Code]
- Highlights are outlines (section 4.2), not emission. [Code]

## 3. Camera

`Camera3D` at (71, 14, 0), looking along −X and 9.48° downwards, **FOV 10.01°** (telephoto look, low perspective distortion). Task 16 (owner, 2026-12-19) zoomed in 1.2× (was 12° and 10° down): the vessels fill 61 % of the width instead of 51 %, the Guardian's top stays 20 px below the screen top, and the buttons moved to the right side to make room. The zoom applies to every camera position below. Positions used by tweens in `main.gd`: [Code] [Test]

| Name | Position | Use |
|---|---|---|
| `cameraOrigin` | (71, 14, 0) | Play view; restored on reset (0.5 s, `TRANS_BACK`). |
| `cameraGuardian` | (32, 12, 0), rotation y + 0.55° | Close-up of the Guardian at the end of a game (1 s, `TRANS_CIRC`). |
| `cameraEntry` | (43.4, 9.2, 0) | View of the temple entrance (2 s). |
| `cameraEntryGo` | (31, 7.5, 0) | Final approach while the screen fades to black (3 s). |

## 4. Materials and shaders

### 4.1 Unshaded baked materials

| Owner | Material | Texture | Label |
|---|---|---|---|
| Vessel (`vase.tscn`) | `StandardMaterial3D`, unshaded, **local to scene** | `vaseMaterial.png` 1024² | [Code] |
| Temple (`temple.tscn`) | unshaded | `templeMaterial.png` 1024² (Cycles bake, lighting included; Task 16). The back of the lintel top and the niche floor are painted by `fix_lintel_band.py`: they lie at the same height, so the bake left them black (Task 24) | [Code] |
| Temple doors (`templeDoor.tscn`) | unshaded; right door `uv1_offset` 0.5 (`temple.tscn`) | `templeDoorMaterial.png` 512 × 1024, both door fronts side by side (Cycles bake by `bake_doors.py`; Task 17) | [Code] |
| Stairs | unshaded | `stairsMaterial.png` 1024² | [Code] |
| Mountain card (in `main.tscn`) | unshaded | `mountainMaterial.png` 2048² (render from the game camera; Task 16) | [Code] |
| Guardian head, helmet, neck dress | unshaded | `guardianMaterial.png`, `helmetMaterial.png`, `neckdressMaterial.png`, 1024² each (Task 23: white marble, warm veins, orange carved symbols; `bake_guardian.py`) | [Code] |
| `mountainEntry` / `entryLight` | unshaded black / unshaded white | — | [Code] |
| Final scene: cave, props, statues | `projected_bake.gdshader`, unshaded | `finalScene_cave.png`, `finalScene_props.png`, `finalScene_statues.png`, 2048 × 1024 each (section 8) | [Code] |

### 4.2 Outline shaders (`selectObjectShader.gdshader`, `outline_solver.gdshader`)

Both are the same "inverted hull" shader: `unshaded, cull_front`; the vertex is pushed out along its normal by `outline_width`, and the fragment paints `outline_color`. It is attached as the `next_pass` of the vessel's material by `vase.gd::set_outline_enabled()`, so it draws a coloured rim around the vessel. [Code]

| Shader | Instance | Colour | Width | Use |
|---|---|---|---|---|
| `selectObjectShader` | `vase.tscn` → `selection_outline_material` | green (0, 0.77, 0) | 0.05 | Player's selection |
| `outline_solver` | `main.tscn` → `solver_outline_material` | red (1, 0.15, 0.16) | 0.05 | Solver's choice (same red for a winning and a random move, Task 6 / B17) |

The alpha of `outline_color` (0.49) is not used: the shader writes `ALBEDO` only, so the outline is opaque. [Code]

### 4.3 Fire shader (`quadMeshShader.gdshader`)

A `spatial`, `unshaded` shader on one quad per vessel (`fatuo`), with a **local** `ShaderMaterial` per vessel (Task 6). [Code]

- **Billboard around the vertical axis** (Task 6, B24): `MODELVIEW_MATRIX` is rebuilt from the model position and scale only, like Godot's "Y-Billboard". The vessel's random rotation therefore does not turn the flame, and the flame stays upright. [Code] [Test]
- **Flame:** a noise texture scrolled by `fire_time` (driven by `vase.gd`), shaped by a mask curve and `fire_filter`/`fire_power`, coloured between `edge_color` and `base_color`. Since Task 15 the outline is conical: `cone_base_width` 1.3 at the base, `cone_top_width` 0.6 at the top (owner, 2026-12-17). [Code] [Test] Since Task 16 the side edge is soft (owner, 2026-12-19, version 2 of 3): `edge_brightness` 1.0 keeps the colour bright up to the edge (it was darkened by the mask while the opacity stayed near full, which drew a dark violet rim) and `edge_fade` 0.5 fades the opacity over the outer half of the mask. Both default to 0 (the old look). No measurable cost on the A11 (47.6 → 47.3 fps). [Code] [Test] Since Task 24 the lowest 8 % of the flame narrows to the opening (`base_pinch` 0.25, `base_pinch_height` 0.08) and the quad sits 0.08 lower, so no gap shows between the rim and the fire. [Code] [Test]
- **Dissolve:** `dissolve_amount` 0 = full fire, 1 = no fire; `dissolve_invert` chooses the direction (lighting vs going out). Since Task 15 the bottom-to-top cut is mixed with a static random pattern per vessel (`fade_random` 0.5, `fade_noise_scale` 1.5, `fade_seed` set by `vase.gd`) with soft edges (`dissolve_softness` 0.3), so soft patches vanish while the fade rises. `vase.gd` moves it over 1.0 s (was 1.5 s) and slows the flame down as it fades. All values chosen by the owner on 2026-12-17 from comparison renders. [Code] [Test]

## 5. Fire (history)

The particle fire (`GPUParticles3D`, 400 particles per vessel) was dropped in Task 6. On the A11 it cost ≈ 95 ms per frame and looked bad. The shader fire replaced it. Its quad is hidden once the fire is fully out, because an invisible quad still costs pixels. [Code] [Test]

## 6. Meshes and scene file sizes

Meshes are embedded in the `.tscn` files, except the carved temple and the cliff card (Task 16) and the temple door (Task 17), which are OBJ files in `app/meshes/carved/` made by `Blender/tools/bake_carved.py` and `bake_doors.py`. The temple symbol on the wall above the Guardian was removed in Task 17 (`SYMBOL_ON = False` in `build_carved_poc.py`): it is on the doors now. Task 22: the facade carries the owner's inscriptions and wall figures (`templeInscriptions.png`, `templeWalls.png`, hand-made UV maps), and its 18 random square holes were replaced by 4 fixed ones (0.276 m, in line with the tops of the flag-pole channels). Triangle counts are read from the scene and OBJ files (render mesh only). [Code] Task 23: the Guardian helmet and neck dress are OBJ files in `app/meshes/guardian/` made by `bake_guardian.py`. Task 24: the final scene uses three OBJ files in `app/meshes/finalScene/` (section 8).

| Element | File (size) | Triangles | Instances | Total |
|---|---|---|---|---|
| Vessel | `vase.tscn` (129 KB) | 2,176 + fire quad 2 | 34 | 74,052 |
| Guardian head | `guardian.tscn` (7.5 MB) | 20,000 (12,352 vertices, 20 blend shapes) | 1 | 20,000 |
| Guardian helmet / neck dress | `app/meshes/guardian/helmet.obj`, `neckdress.obj` (Task 23) | 6,320 / 6,100 | 1 | 12,420 |
| Temple | `meshes/carved/temple_carved.obj` (27 KB) | 329 | 1 | 329 |
| Temple doors | `meshes/carved/temple_door.obj` (1 KB) | 12 | 2 | 24 |
| Stairs | `stairs.tscn` (23 KB) | 390 | 1 | 390 |
| Mountain card, entry, light | `meshes/carved/mountain_card.obj` (316 KB), `main.tscn` | 3,584 + 32 + 2 | 1 | 3,618 |
| **Scene** | | | | **≈ 111 k** |

On 2026-12-05 the scene had ≈ 3.5 M triangles and ≈ 309 MB of text scenes. [Code]

Most of the Guardian file is the blend-shape data. The head is at the upper limit of the art budget, and with the helmet and neck dress the Guardian is above it (document 06). It still runs at the frame cap. [Code] [Test]

Known limit of the low-poly head (Task 9): the inside of the open mouth shows a few jagged triangles at close range. [Test]

## 7. Blender sources and tools

| File | Content |
|---|---|
| `Blender/Nimortal.blend` | The whole scene, with the low-poly models and baked textures (owner). |
| `Blender/guardian.blend` | The Guardian only, original dense head: 143,820 triangles, 51 ARKit shape keys, NLA actions `win`/`lose` (84 frames at 24 fps = 3.5 s), no textures (owner). |
| `Blender/guardian_lowpoly.blend` | Output of `decimate_guardian.py`: 20,000 triangles, 10,047 vertices, 20 shape keys, NLA `win`/`lose`. |
| `Blender/NimortalCarved.blend` | Carved temple and cliff (Tasks 16, 17, 22) and, since Task 23, the Guardian reference (dense head, helmet, neck dress) with its white-marble materials: source of the baked temple, cliff card, doors and Guardian (`bake_carved.py`, `bake_doors.py`, `bake_guardian.py`). After every `bake_carved.py`, run `fix_lintel_band.py` once (Task 24). The facade is hand-edited (owner's inscription UV maps; holes moved once by `facade_holes.py`, Task 22): `build_carved_poc.py` refuses a full build or `--temple-only` without `--force`, which would rebuild the facade and lose that work. `--cliff-only` and `--ground-only` still run. |
| `Blender/finalScene_reference_01.blend` | The two base bodies (male, female) with their rigs, helmet, tall cap and neck pieces (owner; Blender's Human Base Meshes). |
| `Blender/finalScene_male_pose1_v3.blend`, `finalScene_male_pose2.blend`, `finalScene_female_pose1.blend`, `finalScene_female_pose2.blend` | The four dressed statues, made by `build_statue_robes.py` and approved by the owner (Task 24). |
| `Blender/final_scene_bake/` | Result of `bake_final_scene.py`: pictures, meshes and `projector.json` (camera values). |
| `Blender/textures/` | Baked textures; `textures/images/` holds the owner's inscription and figure images. |

Tools (Blender 5.3, headless; Task 9): [Code] [Test]

```text
blender -b Blender/guardian.blend --python Blender/tools/decimate_guardian.py -- 20000 Blender/guardian_lowpoly.blend
blender -b Blender/guardian_lowpoly.blend --python Blender/tools/export_guardian_glb.py -- app/glb/guardian/nimGuardian.glb
```

- `decimate_guardian.py` keeps only the shape keys that an action animates (20 of 51). It stores each key's offsets as point attributes, decimates the mesh (Decimate → Collapse) to the target, and rebuilds the keys from the carried offsets. It copies the keys' static values and the NLA strips' timing. The source file is not modified.
- `export_guardian_glb.py` mutes the NLA in memory and exports a `.glb` with the shape keys and one animation per action (`export_animation_mode='ACTIONS'`, forced sampling, placeholder materials: Godot uses its own unshaded material).
- Lessons (Task 9): in glTF "NLA tracks" mode, the exporter reduced most shape-key tracks to one constant key. Decimating without copying the static shape-key values left a smile always on. ACTIONS mode with the NLA muted gives animations identical to the originals (maximum difference 0.0 over 21 tracks).
- **Manual step:** `guardian.tscn` is a hand-assembled scene, not an inherited `.glb` scene. In Task 9 its head mesh and animations were copied from the `.glb` with throwaway headless scripts (not kept in the project). Two fixes were needed after saving: the UIDs were restored by hand, and the animations were renamed (`playerWin` ← `lose`, `playerLose` ← `win`). A new Guardian needs the same step (document 05, recommendation).

Guardian texture (Task 23, 2026-12-24): [Code] [Test]

```text
blender -b Blender/NimortalCarved.blend --python Blender/tools/guardian_material.py -- [--veins grey|warm|mixed] [--save] [--render DIR]
blender -b Blender/NimortalCarved.blend --python Blender/tools/bake_guardian.py -- [samples]
```

- `guardian_material.py` builds the three Guardian materials: procedural white marble (ridged-noise veins, golden ochre, in `nimGuardian` object space so veins continue across the pieces; 25 % on the face; `VEIN_OFFSET` keeps veins off the symbols) and the symbols (`nimGuardianSign_smooth.png`, `vaseRelieve.png` through the owner's `UVMap_simbolo`) carved 4 mm and filled with the vessels' engraving orange. Helmet shade smooth, edges > 35° sharp.
- `bake_guardian.py` gives helmet and neck dress a "bake" UV map with the symbol area as its own island at ≈ 4× texel density, bakes DIFFUSE (the pieces cast no shadows on each other: faces hidden in Blender are visible in the game) times a 6 cm ambient occlusion at 60 %, 2048² → 1024², and exports both meshes as OBJ in local space. The head is baked on its own UV map, which the low-poly head shares. About 4 min. The .blend is not saved.
- `merge_guardian.py` (one-shot, done) brought the Guardian from the owner's copy into this file.

Help page assets (Task 20, 2026-12-24): [Code] [Test]

| File | Made by | Notes |
|---|---|---|
| `app/images/help/legend.webp` | `blender -b Blender/NimortalCarved.blend --python Blender/tools/render_help.py` | 1600 × 900 still from `CameraRender`, Cycles CUDA, 96 samples + denoise. WebP: Godot could not load Blender's JPEG output. Re-render after temple changes. |
| `app/images/help/vessel_selected.png` | `<godot> --path app -s res://tests/tools/render_help_vessel.gd` (windowed; headless draws nothing) | 360 × 720, transparent; lit, selected vessel. `tests/*` is not exported. |
| `app/images/hand.png` | owner | Hand drawn over the vessel. |
| `app/fonts/GrenzeGotisch-VariableFont_wght.ttf` + `OFL.txt` | owner's font choice; SIL Open Font License 1.1 | Used only by the Help pages. `OFL.txt` ships in the APK (`include_filter`). |

## 8. Final scene (Task 24)

A cave with four statues around a fountain of light, live 3D without lights. It replaced the video `0001-0240.ogv`, deleted on 2026-12-25 (still in the Git history). [Code] [Test]

**How it works.** The camera moves less than half a metre, so Blender renders each layer once from a point half way (the projector), and `projected_bake.gdshader` projects the picture back on a reduced mesh. The meshes need no UVs. The picture is right only near this camera path. Against the full Blender scene, 0.12 % and 0.17 % of the pixels differ by more than 12 % at the start and the end of the move. [Code] [Test]

| Layer | Mesh (`app/meshes/finalScene/`) | Triangles | Picture (`app/textures/`) |
|---|---|---|---|
| Cave | `cave.obj` (208 KB) | 6,000 | `finalScene_cave.png` |
| Fountain base, floor, plinths, rocks | `props.obj` (352 KB) | 8,999 | `finalScene_props.png` |
| Four statues | `statues.obj` (1.3 MB) | 32,000 | `finalScene_statues.png` |
| Light column | one rectangle | 2 | none: `fountain_light.gdshader` computes glass edge, haze and halo |
| Sparkles | 700 rhombs in one mesh, built in code | 1,400 | none: `fountain_sparkles.gdshader` |

Making it again (Blender 5.3, headless), in this order: [Code]

```text
blender -b Blender/finalScene_reference_01.blend --python Blender/tools/build_statue_robes.py -- <pose> <out.blend> <render folder> [cloth.blend]
blender -b Blender/finalScene_<pose>.blend --python Blender/tools/statue_join.py -- <name> <statue folder>/<name>.blend <triangles>
blender -b --factory-startup --python Blender/tools/build_final_scene.py -- <statue folder> <scene.blend> <render folder> 100 45
blender -b --factory-startup <scene.blend> --python Blender/tools/bake_final_scene.py -- Blender/final_scene_bake
```

- `<pose>` is `male_pose1`, `male_pose2`, `female_pose1` or `female_pose2`; the poses are in `statue_poses.py`. The third step writes the scene file; the one used in the game is `Blender/finalScene_cave_v3_lens45.blend`.
- Then copy the pictures and meshes from `Blender/final_scene_bake/` to `app/textures/finalScene_*.png` and `app/meshes/finalScene/`. If the camera or the lens changed, copy the values of `projector.json` into the three materials, the camera and `finalScene.gd`; `test_final_scene.gd` fails if they do not match.
- Look (owner, 2026-12-25): cool white light, grey rock, statues between white marble and aged stone, faint veins on the robes only, wet floor, no stalagmites. Colours, brightness and sparkle speed are changed in Godot (document 02 §3.7).
- Lessons: in the Compatibility renderer, `blend_add` adds ALBEDO directly to the screen colours, so the light shader works out the difference itself. With physical light units on, the background is multiplied by 30,000 unless `background_intensity` is 1.

## 9. Performance (measured)

Reference phone: Samsung Galaxy A11 (SM-A115M, Snapdragon 450 / Adreno 506, 2.9 GB RAM, Android 12, **32-bit** userland, 720 × 1560). Debug APK, Compatibility renderer. [Test]

### 9.1 Evolution

| Date (task) | State | Frame rate | Cold start | Debug APK |
|---|---|---|---|---|
| 2026-12-08 (Task 4) | Dense scene, 3 lights, particles; Compatibility | 2–3 fps | 9.2 s | 481 MB |
| 2026-12-08 (Task 6) | Shader fire | 3–4 fps | — | — |
| 2026-12-17 (Task 7) | Owner's low-poly redesign, no lights, dense Guardian | 60 fps (cap) | 8.3 s | 244 MB |
| 2026-12-17 (Task 9) | Low-poly Guardian | 60 fps (cap) | 5.5 / 5.6 / 5.4 s | 93 MB |
| 2026-12-17 (Task 10) | Unused files removed | 60 fps (cap) | 5.5 / 5.5 / 5.3 s | 78 MB |
| 2026-12-17 (Task 13) | UI images imported at 256 px | not measured | not measured | 57 MB |
| 2026-12-19 (Task 16) | Carved temple, cliff card 2048², zoomed camera, 3D at 75 %, soft fire edge | 47.3 fps (full scene) | ≈ 5.1 s (5.23 / 5.23 / 4.84) | 58.4 MB |
| 2026-12-25 (Task 24) | 3D final scene instead of the video | game 57–59 fps, final scene 60 fps (51 and 53 in its first two seconds), both read with `--print-fps` | not measured | 57.8 MB |
| 2026-12-27 (Task 21) | Music and sounds | game 54–58 fps (`--print-fps`, first audio build) | not measured | 63.5 MB |

Cold start = from the "Start proc" line to Godot's first "reset" line in `logcat` (up to Task 10). That `print` was removed in Task 14 (B18); since Task 16 the end marker is `OnGodotMainLoopStarted` (`logcat -v epoch`), which comes slightly earlier, so the two series are close but not identical. The Mobile renderer was about half as fast and started in 16.8 s (Task 4). [Test]

### 9.2 Perf probe

`app/tests/perf_probe/` runs the real `main.tscn` and measures each configuration for 5 s after 2 s of settling. It writes one line per configuration and a summary to the log (`adb logcat -s godot`). It is built with the preset "Android perf probe" (feature tag `perfprobe`). Configurations since Task 10: full scene; no Guardian; no temple; no mountain; no stairs; no vessels; vessels without fire; no MSAA; 3D at 50 % resolution; vessels + fire only; vessels only, no fire; nothing (camera only); Guardian close-up with its animation playing. [Code]

Result on the A11, 2026-12-17: every configuration at the 60 fps cap (full scene 58.6 fps, worst frame 19 ms; Guardian close-up with animation 59.8 fps, one frame of 40 ms). The Task 5 measurement of the dense scene (417 ms per frame) is in `TASKS.md` and document 06. [Test]

Result on the A11, 2026-12-19 (Task 16, 3D at 75 %, zoomed camera, soft fire edge): full scene 47.3 fps; vessels and fire only 60; Guardian close-up with animation 60. Same build with the 3D at 100 % / 85 % / 50 %: 37.1 / 40.2 / 60.2 fps; without MSAA 58.6. The scene already ran at ≈ 45 fps before the carved scene went in (commit `39754f8`, 45.4 fps): the drop from 58.6 (Task 10) happened between Tasks 10 and 16 and was not traced. [Test]

### 9.3 Remaining size items

- UI images: fixed in Task 13 (imported at 256 × 256; debug APK 78 → 57 MB). [Test]
- `glb/guardian/nimGuardian.glb` (6 MB) is not used by any scene but is very probably exported. [Code] / [Inferred]

## 10. Android export

| Item | Value | Label |
|---|---|---|
| Presets | "Android" (store bundle, Task 25), "Android debug" (game; `exclude_filter="tests/*"`), "Android perf probe" (`custom_features="perfprobe"`) | [Code] |
| Package | `com.msalvide.nimortal` for "Android" (permanent after the first upload; owner, 2026-12-29); `com.msalvide.nimortal.debug` for the other two, so that test builds install next to the store version | [Code] |
| Version | `version/name="0.9.0"`, `version/code=1` | [Code] |
| Architectures | "Android": `armeabi-v7a` and `arm64-v8a`. Debug presets: `armeabi-v7a` only, because the A11 runs 32-bit Android. | [Code] [Test] |
| Gradle build | "Android" only: AAB, min SDK 24, target SDK 36. The template goes in `app/android/` (not in Git): add `--install-android-build-template` to the export command if it is missing. | [Code] |
| Icon | `app/icon/` (launcher layers) and `store/graphics/icon_512.png` (Play listing), made from the game by `sh store/tools/make_icon.sh <godot>` | [Code] |
| Store material | `store/`: listing texts EN/ES, screenshots, feature graphic, privacy policy templates, Play Console answers; the scripts that make them are in `store/tools/` | [Code] |
| Export filter | `all_resources`; "Android debug" also includes `fonts/OFL.txt` (Task 20) | [Code] |
| Headless export | `Godot_v4.7.2-stable_win64_console.exe --headless --path app --export-debug "Android debug" ../build/<name>.apk`, with the editor closed | [Test] |
| Frame rate without code | Since Godot 4.7 the options cannot be given from `adb`: set `command_line/extra_args="--print-fps"` in the export preset of a test build, start it with `adb shell am start -n com.msalvide.nimortal.debug/com.godot.game.GodotAppLauncher` and read `adb logcat -s godot`. To open one scene directly, make it the main scene of the test build (`--scene` is refused). Do not commit either change. | [Test] |

## 11. Audio

Task 21 (2026-12-27). The code is in `Audio` (document 02 §2.4). The files in `app/audio/` are copies made for the game; the owner's originals, with links, authors and licences (Pixabay Content License or CC0), are in `audio_sources/` and do not go into the APK. [Code]

| File in `app/audio/` | Plays when | Length |
|---|---|---|
| `backgroundMusic.ogg` | game, looped, until the gong of a win | 212 s |
| `finalSceneMusic.ogg` | final scene, looped | 193 s |
| `selectVase.wav` | a lit vessel is selected or deselected; solver's move | 0.15 s |
| `deleteVase.wav` | the player or the solver puts out vessels | 1.8 s |
| `buttonsUI.wav` | random, settings, close, language, tabs, help Back / Next | 0.33 s |
| `reset.wav` | reset, in the game and in the final scene | 1.6 s |
| `victory.wav` | the player's last fire is out (gong) | 3.0 s |
| `playerWin.wav`, `playerLose.wav` | with the Guardian's animation of the same name | 1.76 s, 4.56 s |
| `templeDoors.wav` | the doors open; they move for as long as it lasts | 2.4 s |

- Sounds: 16-bit WAV, mono, trimmed with `ffmpeg`, peak at −3 dB (`templeDoors` −3.5 dB). Music: OGG Vorbis; the game track is unchanged, the final one has less bass and more mids and treble, so that it carries on a phone speaker (owner, 2026-12-29; `ffmpeg` command in `audio_sources/README.md`); `Audio` plays the game track at −3.0 dB and the final one at −0.5 dB (≈ −13.4 and −12.6 LUFS; above 500 Hz −20.4 and −21.2 LUFS). [Code]
- To replace a sound, put the new file in `app/audio/` with the same name; the doors and the screen fade follow the length of `templeDoors.wav`. [Code]
- On the A11 the audio pauses when the app goes to the background (Home) and goes on when it returns. [Test]
- When the program closes with music playing, Godot logs "resources still in use at exit". It only happens while quitting and has no effect. [Test]

## 12. Requirements to open and run the project

| Requirement | Detail | Label |
|---|---|---|
| Godot | 4.7.2 stable (4.5.1 until 2026-12-29; Task 25). Newer 4.x versions may convert the project on open. | [Code] |
| Project path | Open `app/project.godot` (the Godot project is in `app/`). | [Code] |
| Source | `git clone` of the private repository plus `git lfs pull` (images, `.glb`, `.blend`, `guardian.tscn` are in LFS). | [Code] |
| Disk | ≈ 60 MB for `app/` without the cache; the first open imports everything and creates `.godot/` (≈ 940 MB). | [Code] |
| Blender | 5.3, only to change the art or to run the Guardian tools. | [Code] |
| External plugins/addons | None. | [Code] |
| Android | JDK 17, Android SDK and debug keystore in the Godot editor settings; Godot 4.7.2 export templates. | [Test] |
| Editor closed | Headless import/export and edits to `project.godot` or scenes by tools need the editor closed (it can overwrite them). | [Test] |
| Project tests | From the repository root: `Godot_v4.7.2-stable_win64_console.exe --headless --path app -s res://tests/run_tests.gd` (add `-- solver` or another file-name part to run some tests only). Prints PASS/FAIL per test, exits with code 1 on any failure (≈ 75 s in one run; groups can run at the same time in separate processes). Tests that measure time can fail on a busy PC, for example during an export: run them again alone. Also read the log for engine `ERROR` lines. | [Test] |

## 13. Relation to `GODOT_ANDROID_PLAYBOOK.md`

The playbook was written for *Join the Points!* (Godot 4.7.2); §9–§10 were added from this project. [Code]

| Playbook item | State in this project |
|---|---|
| Use `gl_compatibility` for low-end phones | Done (Task 7). |
| `get_tree().quit()` crashes on Android; move the task to background | Done in `SceneManager.quit_app()`; quit and Back checked on the A11 (Task 3/4). |
| Gradle build template, store package, release keystore, AAB | Yes (Task 25, 2026-12-29): signed bundle `build/nimortal-0.9.0-1.aab`, 75 MB; made with `--export-release "Android"`. The upload key belongs to the owner and is not in the project. |
| Both ABIs for the store | Yes, in the "Android" preset (Task 25). |
| Landscape manifest declaration | Checked in the bundle: `screenOrientation="landscape"` (Task 25). [Test] |
| EN + ES texts with a translation test | Not yet: the only texts (`YOU WIN`/`YOU LOSE`) are hidden. |
| Headless tests in `app/tests/` | Yes since Task 14: 35 tests since Task 27 (solver, end of game, reset, UI, settings, help, final scene, audio, ads, purchase), one runner: `<godot> --headless --path app -s res://tests/run_tests.gd` (exit code 1 on failure). Run before every release. |
| AdMob, ads every 4 games | Done (Task 26, 2026-12-31): full-screen ad as a new game starts, `app/scripts/ads.gd`; live on the closed test in 0.9.1. |
| Purchase that removes the ads | In progress (Task 27): code and Settings buttons done (document 02 §2.6); product, console forms and real test pending; planned for 0.9.2. |
| Engine version | 4.7.2, the same as in the playbook (since Task 25). |
