# 04 — Rendering, assets and configuration

Language: **English** · [Español](../es/04_rendering_assets_and_configuration.md) · [Index](README.md)

## 1. Rendering settings (`project.godot` → `[rendering]`)

| Key | Value | Meaning | Label |
|---|---|---|---|
| `renderer/rendering_method` | `mobile` | Forward Mobile renderer (Vulkan on desktop/Android; D3D12/Metal where applicable). **Not** the Compatibility (OpenGL) renderer recommended for low-end phones in `GODOT_ANDROID_PLAYBOOK.md`. | [Code] |
| `lights_and_shadows/use_physical_light_units` | `true` | Lights in lux, emission in nits, camera exposure from physical parameters. | [Code] |
| `anti_aliasing/quality/msaa_3d` | `2` | 4× MSAA for 3D. | [Code] |
| `anti_aliasing/quality/screen_space_aa` | `1` | FXAA, on top of MSAA. | [Code] |
| `anti_aliasing/screen_space_roughness_limiter/amount` | `4.0` | Roughness limiter strength (default 0.25). | [Code] |
| `anti_aliasing/screen_space_roughness_limiter/limit` | `1.0` | Maximum limiter value (default 0.18). | [Code] |
| `textures/default_filters/anisotropic_filtering_level` | `3` | 8× anisotropic filtering (default 4×). | [Code] |
| `textures/canvas_textures/default_texture_filter` | `0` | Nearest filtering for 2D/UI textures (pixelated scaling of the button images). | [Code] |
| `textures/decals/filter`, `textures/light_projectors/filter` | `0` | Nearest (no decals or projectors are used). | [Code] |
| `textures/lossless_compression/force_png` | `true` | Lossless textures stored as PNG instead of WebP. | [Code] |

Display: 1280 × 720 base viewport, `stretch/mode = "viewport"` (the scene is rendered at 1280×720 and scaled), default aspect handling (`keep`), no orientation setting (landscape default). [Code]

## 2. Environment and lighting

- **No `WorldEnvironment` / `Environment` resource exists** in any scene. The background, ambient light and tone mapping are the engine defaults; the four HDRI skies in `textures/environment/` are not used. [Code]
- No `CameraAttributes` resource is set on the camera, so with physical light units the exposure is the engine default. The visual effect of the low light values (0.5–1.0 lux) and the 0.20-nit selection emission was not observed. [Code] / [Unverified]
- Lights in `main.tscn`: [Code]

| Light | Intensity | Shadows | Notes |
|---|---|---|---|
| `DirectionalLight3D` | 0.5 lux | yes, orthogonal, max distance 5, normal bias 0.929 | |
| `DirectionalLight3D2` | 1.0 lux, slightly cyan | yes, orthogonal, max distance 70 | |
| `DirectionalLight3D3` | 0.7 lux | no (max distance 0) | points straight down |

- Emissive elements: `entryLight` (thin quad behind the temple doors, emission `Color(2,2,2)`), the vessels' highlight (green/red emission on the shared marble material) and the additive particle fires. [Code]

## 3. Camera

`Camera3D` at (71, 14, 0), looking along −X and about 10° downwards, **FOV 12°** (telephoto look, low perspective distortion). Positions used by tweens: [Code]

| Name | Position | Use |
|---|---|---|
| `cameraOrigin` | (71, 14, 0) | Play view; restored on reset (0.5 s, `TRANS_BACK`). |
| `cameraGuardian` | (32, 12, 0), rotation y + 0.55° | Close-up of the Guardian at the end of a game (1 s, `TRANS_CIRC`). |
| `cameraEntry` | (43.4, 9.2, 0) | View of the temple entrance (2 s). |
| `cameraEntryGo` | (31, 7.5, 0) | Final approach while the screen fades to black (3 s). |

## 4. Materials and shader

### 4.1 `texture_UV_transform.gdshader`

A `spatial` shader, converted from a StandardMaterial3D (header comment: Godot 4.5.1), that adds a UV transform: [Code]

$$uv' = R_\theta\big((UV \cdot escala + desplazamiento) - 0.5\big) + 0.5$$

| Uniform | Type / hint | Role |
|---|---|---|
| `albedo_tex` | `sampler2D`, `source_color`, default white | Albedo |
| `normal_tex` | `hint_normal` | Normal map (`NORMAL_MAP`) |
| `roughness_tex` | `hint_roughness_r` | Roughness from the red channel |
| `ao_tex` | default white | Ambient occlusion (never assigned by any material) |
| `intensidad_normal` | 0–5 | `NORMAL_MAP_DEPTH` |
| `intensidad_roughness` | 0–2 | Multiplier, clamped to [0, 1] |
| `intensidad_ao` | 0–1 | `AO_LIGHT_AFFECT` |
| `es_mapa_specular` | bool | Inverts the roughness map (for specular/gloss maps) |
| `rotacion_grados` | 0–360 | UV rotation around (0.5, 0.5) |
| `desplazamiento` | vec2 | UV offset |
| `escala` | vec2 | UV scale |

Used by: `floor.tscn` (scale 10 × 10), the 7 parts of `pilono.tscn` (each with its own offset/scale/rotation) and `stairs.tscn` (albedo only). [Code]

### 4.2 StandardMaterial3D materials

| Owner | Textures | Notes | Label |
|---|---|---|---|
| Vessel (`vase.tscn`) | `marble_110` basecolor, normal (scale 7.1), roughness | Sub-resource **shared by all vessel instances** (no `resource_local_to_scene`); the code modifies it for highlighting. | [Code] / [Inferred] |
| Mountain | `marble_cliff_05` diff, normal, rough | | [Code] |
| Guardian parts | mostly untextured materials (`normal_enabled` without texture on some) | Matches `appStatus.md`: final textures are not applied yet. | [Code] |
| `mountainEntry` | default material | | [Code] |

## 5. Particles (`fatuo`)

`GPUParticles3D`, 400 particles per vessel, additive unshaded billboards. Lifetime is set by code: 4.5 s when a vessel becomes active, 1.0 s when it is extinguished (so the fire fades out quickly), 0.1 s during reset. With 35 instances (34 + the extra vessel), up to 13,600 particles can be alive when all 34 playable vessels are active (the extra one never emits). [Code] `appStatus.md` already identifies this as a mobile risk and mentions an alternative shader-based fire kept outside the project. [Code]

## 6. Meshes and scene file sizes

Meshes are embedded in the `.tscn` files as base64 text (scene format 4). Vertex counts below are read from the scene files and include the separate shadow meshes where present. [Code]

| Scene | File size | Vertices (all surfaces) | Instances in `main` |
|---|---|---|---|
| `guardian.tscn` | 227 MB | 1,737,078 (9 surfaces) | 1 |
| `pilono.tscn` | 66 MB | 1,188,159 (14 surfaces) | 1 |
| `buttonBox.tscn` | 40 MB | 527,258 | 0 (unused) |
| `mountain.tscn` | 8.5 MB | 137,291 | 1 |
| `vase.tscn` | 6.8 MB | 102,689 (render mesh 51,489; 102,396 triangles) | 35 |
| `stairs.tscn` | 71 KB | 1,864 | 1 |
| `floor.tscn` | 3 KB | 32 | 1 |

The 35 vessels alone account for ≈ 3.6 million triangles per frame (before culling). Together with the Guardian and the temple, the scene is in the multi-million-triangle range. [Code] (render cost not measured: [Unverified])

## 7. Video

| File | Codec | Resolution | Frame rate | Duration | Used |
|---|---|---|---|---|---|
| `videos/0001-0240.ogv` | Theora | 1280 × 720 | 24 fps | 10.0 s (240 frames) | yes, `finalScene` |
| `videos/finalScene.ogv` | Theora | 2550 × 1440 | 24 fps | 10.0 s | no |

Metadata read with `ffprobe` (read-only). The `finalScene` timer pauses playback at 8 s, so the last 2 s (48 frames) are never shown and the frame at 8 s stays on screen. Whether this is intentional is not documented. [Code] The visual content of the videos was not viewed. [Unverified]

## 8. Audio

There is no audio: no audio files, no `AudioStreamPlayer` nodes, no audio bus layout. `appStatus.md` lists music and sound effects as pending. [Code]

## 9. Performance considerations

| Observation | Likely impact | Label |
|---|---|---|
| ≈ 309 MB of **text** scene data parsed when `main.tscn` loads (base64 meshes decoded on the main thread, no threaded loading) | Most probable main cause of the slow start reported in `appStatus.md` | [Code] / [Inferred] |
| Multi-million-triangle scene; 35 × 102k-triangle vessels | GPU vertex load, especially on mobile | [Code] / [Inferred] |
| 13,600 GPU particles, additive overdraw | Fill-rate cost on mobile | [Inferred] |
| Two shadow-casting directional lights | Extra shadow passes | [Inferred] |
| 4× MSAA + FXAA + 8× anisotropic | Higher than needed on low-end phones | [Inferred] |
| Mobile (Vulkan) renderer | Not available or slower on some low-end Android devices; the playbook recommends `gl_compatibility` | [Inferred] |
| All 25 `.glb` files are imported although unused (≈ 173 MB of sources, more in `.godot/imported/`) | Longer imports; would be exported unless excluded | [Code] / [Inferred] |

No measurement was taken; these are risks to be confirmed by profiling. [Unverified]

## 10. Requirements to open and run the project

| Requirement | Detail | Label |
|---|---|---|
| Godot | 4.5.1 stable (the version recorded by the editor). Newer 4.x versions may convert the project on open. | [Code] |
| Project path | Open `app/project.godot` (the Godot project is in `app/`, not in the repository root). | [Code] |
| Disk | ≈ 1.7 GB with the cache; ≈ 770 MB without `.godot/`. | [Code] |
| First open without `.godot/` | Godot re-imports all assets (long). The texture `images/exitActive.png` cannot be re-imported because its source file is missing: the quit button's pressed texture would be lost on a clean checkout. | [Code] / [Inferred] |
| Blender | Not needed to run; the `.blend` sources are not in the repository. | [Code] |
| External plugins/addons | None (`addons/` does not exist). | [Code] |
| Export | No export presets; Android export (Gradle template, keystore, AAB) is not configured. | [Code] |
| Platform-specific settings | None in `project.godot` (no Android/iOS overrides). | [Code] |

## 11. Relation to `GODOT_ANDROID_PLAYBOOK.md`

The playbook was written for "Join the Points!" (Godot 4.7.2). Points relevant to the current state of this project: [Code] / [Inferred]

| Playbook item | State in this project |
|---|---|
| Use `gl_compatibility` for low-end phones | Uses `mobile`. |
| `get_tree().quit()` crashes on Android (SIGABRT); move the task to background instead | `main._quit()` and `finalScene._quit()` call `get_tree().quit()`. |
| Startup time: TLS certificate bundle override | Not set; minor compared with the scene loading cost. |
| Gradle build template, export presets, package name, debug preset | None configured yet. |
| Portrait lock manifest trap | This app is landscape; the equivalent landscape feature declaration should be checked when exporting. [Unverified] |
| EN + ES texts with a translation test | Texts are hard-coded in English (`YOU WIN`, `YOU LOSE`); no localisation. |
| Headless tests in `app/tests/` | No tests exist. |
| AdMob order of initialisation, interstitial every 4 boards | `appStatus.md` plans ads every four resets; no ad code exists. |
| Engine version | 4.5.1 here vs 4.7.2 in the playbook; playbook steps may differ slightly. |
