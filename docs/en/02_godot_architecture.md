# 02 — Godot architecture

Language: **English** · [Español](../es/02_godot_architecture.md) · [Index](README.md)

## 1. `project.godot`

| Section | Key | Value | Meaning | Label |
|---|---|---|---|---|
| application | `config/name` | `"Nimortal"` | Application name (set by the owner, 2026-12-08). | [Code] |
| application | `run/main_scene` | `res://scenes/main.tscn` | Start scene. | [Code] |
| application | `run/main_scene.perfprobe` | `res://tests/perf_probe/perf_probe.tscn` | Start scene of builds with the `perfprobe` feature tag (document 04 §9). | [Code] |
| application | `config/features` | `"4.7", "GL Compatibility"` | Godot 4.7, Compatibility renderer (Tasks 7, 25). | [Code] |
| application | `config/quit_on_go_back` | `false` | Android Back does not quit the engine; `SceneManager` handles it (Task 3). | [Code] |
| application | `config/icon` | `res://icon/icon.png` | The Guardian (Task 25; document 04 §10). | [Code] |
| application | `config/version` | `"0.9.1"` | Same value as `version/name` in the export presets (Task 25). | [Code] |
| autoload | `Settings` | `*res://scripts/settings.gd` | Singleton, first in the list so the language is set before any text is drawn (Task 19). | [Code] |
| autoload | `EventBus` | `*res://scripts/EventBus.gd` | Singleton (`*` = global variable enabled). | [Code] |
| autoload | `Store` | `*res://scripts/store.gd` | Singleton, before `Ads`, which listens to it (Task 27). | [Code] |
| autoload | `Ads` | `*res://scripts/ads.gd` | Singleton (Task 26). | [Code] |
| autoload | `Audio` | `*res://scripts/audio.gd` | Singleton, before `SceneManager` (Task 21). | [Code] |
| autoload | `SceneManager` | `*res://scripts/sceneManager.gd` | Singleton. | [Code] |
| internationalization | `locale/translations` | `res://locale/es.po` | Spanish texts (Task 19); English texts in scenes and code are the message ids. | [Code] |
| display | `window/size/viewport_width/height` | 1280 × 720 | Base resolution, landscape. | [Code] |
| display | `window/stretch/mode`, `window/stretch/aspect` | `viewport`, `expand` | The frame is rendered at a base height of 720 px and scaled; on wider screens the view widens instead of showing bars (Task 13, B25). | [Code] [Test] |
| rendering | see document 04 | | | |
| input | *(no `[input]` section)* | | No custom input actions; vessels read mouse events (touch is emulated as mouse by default). | [Code] |
| physics | *(no section)* | defaults | Only used for mouse picking of `Area3D`. | [Code] |
| audio | *(no section)* | defaults | Buses Music and Sounds in `default_bus_layout.tres` (the default file name, so no setting is needed; Task 21). | [Code] |

`export_presets.cfg` has two Android presets: "Android debug" (game, package `com.msalvide.nimortal.debug`, `tests/*` excluded) and "Android perf probe" (feature tag `perfprobe`, same package). Details in document 04 §10. [Code]

## 2. Autoloads

### 2.1 `EventBus` (`scripts/EventBus.gd`)

A `Node` that only declares signals:

| Signal | Emitted by | Connected to | Payload |
|---|---|---|---|
| `SymbolSelected(symbol)` | `vase.gd` (left click/tap on a vessel's `Area3D`) | `main._symbolSelected` | the vessel root node |
| `RandomButton(item)` | `UI.gd` (`randomButton.pressed`) | none since Task 14 (`_reset()` reads `randomButton.button_pressed`) | the button |
| `SymbolsPlayerDelete(item)` | `UI.gd` (`deleteButton.pressed`) | `main._symbolsPlayerDelete` | the button (unused) |
| `Reset()` | `UI.gd` (`resetButton.pressed`, both UIs) | `main._reset` **or** `finalScene._reset` (only the scene in the tree exists) | — |
| `Quit()` | `UI.gd` (`quitButton.pressed`, both UIs) | `SceneManager.quit_app` | — |

Connections are made in code in `_ready()`. Since Task 3 the old scene is **freed** at every scene change, and Godot removes the connections of a freed object, so only the current scene receives `Reset`. [Code] [Test]

The former signal `GuardianAnimationFinished` and the script `nimGuardian.gd` were removed in Task 8: `main.gd` now connects to the Guardian's `AnimationPlayer` directly, so a new export of `guardian.tscn` from Blender cannot break the win sequence. [Code]

### 2.2 `SceneManager` (`scripts/sceneManager.gd`)

- `MAIN_SCENE` and `FINAL_SCENE` are `preload`ed `PackedScene` constants: both scenes are loaded once and stay in memory. [Code]
- `go_to_main()` / `go_to_finalScene()` call `get_tree().change_scene_to_packed()`: Godot frees the current scene and instantiates the other, so every visit runs its `_ready()` again. Returning to the game took 29 ms on PC (2026-12-08). [Code] [Test]
- `quit_app()` is the only quit in the app, connected to `EventBus.Quit`. On Android it calls `AndroidRuntime.getActivity().moveTaskToBack(true)` (the app goes to the background, like Home); elsewhere `get_tree().quit()`. Reason: Godot's quit on Android crashed the previous app (playbook §3). After `moveTaskToBack` it loads a fresh main scene, so reopening after Exit or Back starts a new game; Home still resumes (owner, 2026-12-17, Task 15). [Code] [Test on the A11, 2026-12-08 and 2026-12-17]
- `_notification(NOTIFICATION_WM_GO_BACK_REQUEST)`: Android Back first closes an open screen of the group `close_on_back` (`close_open_screen()`; the settings screen, Task 18, owner's option A 2026-12-19); with none open it calls `quit_app()`, like the quit button (owner's decision 2026-12-08). [Code] [Test]
- `_change_to(scene)` enables input before every scene change: the input lock belongs to the root viewport, which outlives the scenes, and the game keeps it on until the final scene (B5, Task 12). [Code] [Test]

### 2.3 `Settings` (`scripts/settings.gd`, Task 19)

- Keeps the player's settings in `user://settings.cfg` (`ConfigFile`, sections `general`, `audio` and `purchase`); a missing file leaves the defaults. [Code] [Test]
- Language (owner's decisions 2026-12-19): `LANGUAGES` = Device (`""`), English (`en`), Español (`es`); default English. `""` follows the phone's language (`OS.get_locale()`); a language other than English or Spanish shows English. The Device option is kept for now and may be removed later. [Code] [Test]
- `set_language(code)` sets `TranslationServer` and saves; Godot redraws every translated `Control` at once. Texts set in code (`resultLabel`) are translated by the label itself, so code keeps the English text. [Code] [Test]
- Volumes (Task 21): `volumes` holds one value per audio bus, 0 to 1 (`DEFAULT_VOLUMES`: Music 0.5, Sounds 1.0). `set_volume(bus, value)` sets the bus (0 mutes it) and saves. [Code] [Test]
- `path` can point to another file: the test runner gives every run its own `user://test_settings_<process>.cfg`, so the player's file is not touched and several runs can go at the same time. [Test]

### 2.4 `Audio` (`scripts/audio.gd`, Task 21)

- One `AudioStreamPlayer` per sound (bus Sounds) and one for the music (bus Music), built in `_ready()`. The autoload outlives the scenes, so a scene change does not cut a sound. [Code] [Test]
- `play(id)`, `stop(id)`, `length(id)`: `id` is a key of `SOUNDS`. `playerWin` and `playerLose` have the names of the Guardian's animations. `selectVase` plays at 75 % (owner, 2026-12-27). [Code]
- `play_music(track)` loops `GAME_MUSIC` or `FINAL_MUSIC`; the track before fades out in 1 s. Asking for the track that is already playing changes nothing, so a reset does not restart the music. [Code] [Test]
- `stop_music()` cuts the music at once. Called with the gong of a win, so there is no music while the Guardian reacts and the doors open; the final scene starts its own (owner, 2026-12-29). The track is forgotten, so the game music also comes back after Exit or Back during a win. [Code] [Test]
- Which event plays which sound: document 04 §11.

### 2.5 `Ads` (`scripts/ads.gd`, Task 26)

- AdMob through the Poing Studios plugin (`addons/admob`, v5.1.0), Android only. At start: Google's consent message where it applies, then the ads SDK, then the first ad is loaded. [Code]
- One full-screen ad every 4 games (`GAMES_PER_AD`), as the new game starts. Only games in which the player put out a vessel count. It listens to the reset button, not to the scene change, so Exit shows no ad. No ad ready: the game goes on, and the ad comes after the next played game. [Code] [Test]
- Debug builds use Google's test ad. "Privacy options" in Settings shows only where Google requires it. [Code] [Test]
- Owners of the purchase (`Settings.ads_removed`): no consent message, no SDK start, no ad. After a refund the ads come back. [Code] [Test]

### 2.6 `Store` (`scripts/store.gd`, Task 27)

- One non-consumable product, `remove_ads`, through the official Google Play Billing plugin (`addons/GodotGooglePlayBilling`, v3.3.0). Release builds on Android only. [Code]
- `check_purchases()` runs at start and for "Restore purchase": the answer of Google Play replaces `Settings.ads_removed`; without an answer the saved value stays, so an owner sees no ads offline. [Code] [Test]
- `purchase()` opens the dialog of Google Play and returns `DONE`, `CANCELED`, `PENDING` or `ERROR`. Every paid purchase is acknowledged; Google refunds the others after 3 days. [Code] [Test]
- `ads_removed_changed` tells `Ads` and the Settings tab. Debug builds buy without paying and can undo it. The tests use a fake Google Play; the real store is still to be tested. [Code] [Test]

## 3. Scenes and node hierarchies

### 3.1 `main.tscn` (root `main`, `Node3D`, script `main.gd`)

```text
main (Node3D) ─ main.gd; export solver_outline_material = ShaderMaterial(outline_solver.gdshader, red)
├── mountainEntry (MeshInstance3D, black unshaded QuadMesh 1.2×2.725, at (4.6, 4.2, −0.06), turned to face the camera)
│   └── entryLight (MeshInstance3D, thin white unshaded QuadMesh 0.09×1.45): the strip of light behind the doors
├── symbols (Node3D)                      ← the 34 vessels are added here at runtime
├── timerPlay (Timer, 1.3 s, one-shot)    → main._on_timer_play_timeout
├── timerSymbolsOff (Timer, 1.3 s, one-shot; connected in code every solver turn with `CONNECT_ONE_SHOT`)
├── CanvasLayer                           ← UI.tscn is added here at runtime
├── Camera3D (current, FOV 10.01°, at (71, 14, 0), looking towards −X and 9.48° down; zoom 1.2 since Task 16, was 12° / 10°)
├── transition (AnimationPlayer: RESET, fade_in, fade_out) → main._on_transition_animation_finished
│   └── ColorRect (black, 2550×1440, hidden)
├── mountain (MeshInstance3D, low-poly card `meshes/carved/mountain_card.obj` in world space (identity transform), unshaded, mountainMaterial.png 2048²; baked by `Blender/tools/bake_carved.py`, Task 16)
├── temple (instance of temple.tscn, scale 1.3, at (6.30, 4.86, 0))
├── stairs (instance of stairs.tscn, at (8.88, 0.07, 0))
└── guardian (instance of guardian.tscn, at (7.82, 7.58, 0); since Task 24 the bust rests on the front part of the lintel and the neck symbol hangs in front of it)
```

[Code] There are no lights and no `WorldEnvironment`: every material is unshaded, and the lighting is baked into the textures (owner's redesign, 2026-12-17). The extra vessel of 2026-12-05 and the `floor` were removed.

Scene geometry: the temple is at x ≈ 6, the camera at x = 71 looking down the −X axis. The four rows of vessels climb the stairs towards the temple. Code row 0 is the highest and closest to the temple (x 10.2–12.5, y 3.85); code row 3 is the lowest and closest to the camera (x 13.6–15.6, y 0.85). The heights were raised by 0.12 by the owner after the vessels grew to scale 0.9 (Task 13). [Code]

### 3.2 `vase.tscn` (root `vase`, `Node3D`, scale 0.9 since Task 13, script `vase.gd`)

```text
vase (Node3D) ─ vase.gd; export selection_outline_material = ShaderMaterial(selectObjectShader.gdshader, green)
└── Area3D                 input_event → vase._on_area_3d_input_event
    ├── CollisionShape3D   (ConvexPolygonShape3D)
    └── vaseFatuo (MeshInstance3D, 2,176 triangles,
        │          surface_material_override/0 = unshaded StandardMaterial3D, vaseMaterial.png, local to scene)
        └── fatuo (MeshInstance3D, QuadMesh, scale 1.2 × 1.8, y = 1.48 (the flame starts inside the opening, Task 24),
                   material_override = ShaderMaterial(quadMeshShader.gdshader), local to scene)
```

- Both materials are `resource_local_to_scene`: every vessel has its own copy, so the outline and the fire of one vessel do not affect the others (B1, fixed by the owner; fire material fixed in Task 6). [Code] [Test]
- `vase.gd` API used by `main.gd`: [Code]
  - `set_lit(lit, animate = true)`: lights or puts out the fire. With `animate`, the shader's `dissolve_amount` moves over 1.0 s; without it (reset), the change is immediate.
  - `is_lit()`: the vessel's active state (the game's record of whether a vessel is still in play).
  - `set_outline_enabled(enabled, material = null)`: sets the material's `next_pass` to an outline material (green by default, or the solver's red) or removes it.
  - Signal `fire_out`: emitted when an animated put-out ends (B22, Task 8).
- `_process()` animates the fire (`fire_time`) and the dissolve, and hides the quad once the fire is out, because an invisible quad still costs pixels. [Code]
- Click: on a pressed left mouse button, emits `EventBus.SymbolSelected(self)`. [Code]

### 3.3 `guardian.tscn` (root `guardian`, `Node3D`; 8.3 MB)

```text
guardian (Node3D)
└── nimGuardian (MeshInstance3D, scale 1.3, head mesh 20,000 triangles / 12,352 vertices, 20 blend shapes,
    │            unshaded, guardianMaterial.png)
    ├── AnimationPlayer (root_node "../..", library: playerLose, playerWin)
    ├── neckdress (MeshInstance3D, 6,100 triangles, meshes/guardian/neckdress.obj, neckdressMaterial.png)
    └── helmet (MeshInstance3D, 6,320 triangles, meshes/guardian/helmet.obj, helmetMaterial.png)
```

- The 20 blend shapes are the ARKit face shapes that the animations use (`jawOpen`, `mouthSmileLeft`, `eyeWideLeft`, …); the other 31 of the original head were removed in Task 9 because no animation moved them. [Code]
- `playerWin` and `playerLose`: 3.5 s each, 21 tracks (20 blend shapes + one rotation track on `nimGuardian`). `playerWin` comes from the Blender action `lose` and `playerLose` from `win` (owner's decision). [Code]
- Frame 0 of both animations is the neutral face, so `AnimationPlayer.stop()` in `_reset()` returns the Guardian to neutral (verified headless after and during an animation, Task 9). [Code] [Test]
- No script and no connection inside the scene (Task 8). [Code]

### 3.4 `temple.tscn` and `templeDoor.tscn`

`temple` (`Node3D`, scale 1.3) → `temple` (`MeshInstance3D`, carved temple `meshes/carved/temple_carved.obj`, 329 triangles, unshaded, `templeMaterial.png` with the inscriptions and wall figures; Tasks 16, 22) with two children `templeDL` and `templeDR`, instances of `templeDoor.tscn` (a box of 12 triangles, `meshes/carved/temple_door.obj`, unshaded, dark bronze texture `templeDoorMaterial.png` with the temple symbol split across both doors; Task 17). Both doors share the mesh, whose front face maps to the left half of the texture; `temple.tscn` gives `templeDR` its own material with `uv1_offset` 0.5 (right half). `main.gd` slides the doors 0.3 units along Z to open them and back on reset. The OBJ is exported triangulated: Godot's OBJ importer splits a concave face wrongly (it covered half the door opening). [Code]

### 3.5 Other scenery

| Element | Content | Material | Label |
|---|---|---|---|
| `stairs.tscn` | `stairs` mesh, 390 triangles | unshaded, `stairsMaterial.png` | [Code] |
| `mountain` (in `main.tscn`) | camera-facing card, 3,584 triangles (`meshes/carved/mountain_card.obj`) | unshaded, `mountainMaterial.png` (2048²) | [Code] |
| `mountainEntry` / `entryLight` (in `main.tscn`) | quads | unshaded black / unshaded white | [Code] |

### 3.6 `UI.tscn` (root `UI`, `Control`, script `UI.gd`)

| Node | Type | Position (px; height 720, width follows the screen) | Behaviour | Label |
|---|---|---|---|---|
| `HBoxContainer` | VBoxContainer since Task 16 (name kept: scripts use the path), separation 20 | anchored right-centre, 75 × 265, 50 px from the right edge | holds the three action buttons | [Code] [Test] |
| `randomButton` | TextureButton, **toggle** | in HBox | `pressed` → `EventBus.RandomButton` | [Code] |
| `deleteButton` | TextureButton, starts disabled | in HBox | `pressed` → `EventBus.SymbolsPlayerDelete` | [Code] |
| `resetButton` | TextureButton | in HBox | `pressed` → `EventBus.Reset` | [Code] |
| `light` (×3) | TextureRect `lightFrame.png`, modulate alpha 0 | children of the three buttons | never changed by code | [Code] |
| `resultLabel` | Label, hidden | anchored at the centre | text set by `main.gd` ("YOU\nWIN"/"YOU\nLOSE", translated: GANASTE/PERDISTE); the lines that showed it are commented out (owner, D6) | [Code] |
| `quitButton` | TextureButton, 75 × 75 | anchored top-right, 50 px from the top and right edges (Task 16) | `pressed` → `EventBus.Quit` | [Code] [Test] |
| `settingButton` | TextureButton, 75 × 75 | anchored bottom-right, 50 px from the bottom and right edges, mirroring quit (Task 18, owner 2026-12-19) | `pressed` → `UI._on_setting_button_pressed` opens `settingsPanel`; lit when usable, dark while input is locked (`_set_input_locked`) | [Code] [Test] |
| `settingsPanel` | ColorRect, black 60 %, full screen, hidden; group `close_on_back` | centred box 1020 × 620 (Task 20): `TabContainer` **Settings** (Language: Device / English / Español, built by `UI.gd` from `Settings.LANGUAGES`; Music and Sounds sliders, 0 = off, Task 21) and **Help** (`help_pages.gd`, Task 20: three pages built in code — The legend, How to play, Buttons — with Back / Next, counter "n / 3", horizontal swipe ≥ 80 px; Grenze Gotisch weight 600 through the Help node's own theme; English message ids translated by `es.po`); `closeButton` | Tasks 18–21; opens on the Settings tab, Help on page 1; takes every tap while open; Close or Android Back hides it | [Code] [Test] |

### 3.7 `finalScene.tscn` (root `finalScene`, `Control`, script `finalScene.gd`)

```text
finalScene (Control, full screen)
├── transition (AnimationPlayer: RESET, fade_in 2 s)
├── world (Node3D, script finalSceneLook.gd: the scene parameters)
│   ├── Camera3D (45° vertical lens; background in the average rock colour)
│   ├── cave, props, statues (MeshInstance3D, meshes/finalScene/*.obj, projected_bake.gdshader)
│   ├── light (one flat rectangle, fountain_light.gdshader)
│   └── sparkles (mesh built in code, fountain_sparkles.gdshader)
├── ColorRect (black, full screen, used by fade_in)
└── CanvasLayer           ← UI_finalScene.tscn is added here at runtime
```

- `UI_finalScene.tscn` reuses `UI.gd` and has only `resetButton` (returns to the game, anchored bottom-centre) and `quitButton` (leaves the app) — owner's decision 2026-12-08. Since Task 16 both show their lit picture. [Code] [Test]
- Button pictures (Task 16, owner 2026-12-19): exit and reset show the lit picture (`*Pressed.png`) whenever a tap works and the dark one (`*Normal.png`) while disabled; `UI.gd` darkens them to 75 % while held. Delete is lit when something is selected; random is a toggle (lit when on). The `light` TextureRect children are never shown. [Code] [Test]
- The UI roots are full screen; the game's `UI` root ignores the mouse (`mouse_filter = ignore`) so taps still reach the vessels (Task 13, checked with a real click). [Code] [Test]
- `finalScene.gd` moves the camera from (0, 0.41, 4.43), pitch 9.5°, to (0, 0.36, 4.05), pitch 10°, in 8 s with a slow start and stop (sine). Then the camera stays, the sparkles keep rising and the reset button fades in (0.8 s); the quit button is there from the start (owner, 2026-12-25). [Code] [Test]
- **Scene parameters** (node `world`, `finalSceneLook.gd`, a `@tool` script: changes show at once in the editor and can be animated): `light_colour` (fountain, sparkles and the light on cave and statues), `scene_tint` (extra colour over cave and statues), `scene_brightness` (0–3, 1 = as baked), `sparkle_speed` (0–10, default 3; 1 = 0.10–0.32 m/s). None needs a new bake. The speed adds up in a `rise` value, so changing it makes no jump. [Code] [Test]
- The camera path and the lens (45° vertical) are fixed by the bake: changing them needs `bake_final_scene.py` again (document 04 §8). [Code]
- The 700 sparkles are one mesh built by `finalSceneLook.gd` at start; it is taken out before the editor saves, so it is not in the scene file. [Code] [Test]

## 4. Scripts

| Script | Attached to | Lines | Summary |
|---|---|---|---|
| `EventBus.gd` | autoload | 7 | 5 signal declarations. |
| `sceneManager.gd` | autoload | 68 | Cached scenes, scene change, single quit, Android Back (section 2.2). |
| `audio.gd` | autoload `Audio` | 89 | Music and sounds (section 2.4). |
| `ads.gd` | autoload `Ads` | 163 | Ads (section 2.5). |
| `store.gd` | autoload `Store` | 173 | Purchase that removes the ads (section 2.6). |
| `main.gd` | `main` | 369 | Game controller (this document and document 03). |
| `vase.gd` | `vase` | 100 | Vessel: fire, outline, click (section 3.2). |
| `UI.gd` | `UI`, `UI_finalScene` | 149 | Buttons → `EventBus` signals; settings window (open, close, language buttons, volume sliders, purchase); button sounds. |
| `settings.gd` | autoload `Settings` | 74 | Player settings in `user://settings.cfg`; language and volumes (section 2.3). |
| `finalScene.gd` | `finalScene` | 52 | Builds the UI, fade-in, 8 s camera move, then shows the reset button; reset → `SceneManager.go_to_main()`. |
| `finalSceneLook.gd` | `finalScene/world` | 97 | Colours, brightness, sparkle mesh and speed (section 3.7). |
| `help_pages.gd` | `UI` (Help tab) | 227 | The three help pages (Task 20). |
| `tests/perf_probe/perf_probe.gd` | `perf_probe.tscn` | — | Frame-rate test (document 04 §9); not part of the game build. |
| `tests/run_tests.gd`, `tests/game_test.gd`, `tests/game/test_*.gd` | — (run with `-s`) | — | Project tests (Task 14): runner, shared helpers, 35 tests in 10 files. Not part of the game build. |

`main.gd` function map:

| Function | Lines | Trigger | Does |
|---|---|---|---|
| `_ready` | 53–75 | scene ready | Connects 4 `EventBus` signals and the Guardian's `animation_finished`, instantiates `UI.tscn` into `CanvasLayer`, calls `_addVases()` and `_reset()`, starts the game music. |
| `_addVases` | 77–95 | `_ready` | Creates 34 `vase.tscn` instances at the hard-coded positions with a random Y rotation, names them `"1"`…`"34"`, sets metadata `row` and `selected`. |
| `_symbolSelected` | 97–113 | `SymbolSelected` | Toggles the selection of an active vessel (green outline), deselects other rows, enables/disables delete. |
| `_symbolsPlayerDelete` | 115–144 | `SymbolsPlayerDelete` | Applies the player's move; on a win, waits for `fire_out` of the last vessel put out, stops the music, plays the gong (`victory`), then `_end_game("playerWin")`; otherwise starts `timerPlay`. |
| `_play` | 148–207 | `timerPlay` (1.3 s) | The solver (document 03): red outline, fires put out, then `timerSymbolsOff`. |
| `_end_game(c)` | 209–224 | win/lose | Leaves input disabled (B5), sets the label text (label stays hidden), starts the Guardian sequence. |
| `_set_input_locked(locked)` | 230–237 | move, end of the solver's turn, end of `playerLose` | Root input on/off; disables exit, reset and settings at the same time so they look dark (Tasks 16, 18). |
| `_reset` | 239–296 | start, `Reset` | Clears data, stops the Guardian (neutral face) and his laugh, closes the doors (tween 1 s), returns the camera (tween 0.5 s), puts every fire out at once, builds the default or random board, lights the chosen fires. |
| `_on_timer_play_timeout` | 300–304 | `timerPlay` | Calls `_play()` while a row is not empty (B12). |
| `_on_timer_symbols_off_timeout(end)` | 306–309 | `timerSymbolsOff` (1.3 s) | Ends the game if `end`, removes the red outlines, one-shot connection (B14). |
| `_symbolsEmittingOff` | 311–317 | above | Removes the solver’s outlines; re-enables input unless the game has ended. |
| `_activeGuardianAnimation(p)` | 319–332 | `_end_game` | Camera tween to the Guardian (1 s), then plays the animation `playerWin`/`playerLose` and its sound. |
| `_guardianAnimationFinished(name)` | 334–338 | Guardian `animation_finished` | If `playerWin`: `_tweendoors()`; if `playerLose`: re-enables input. |
| `_tweendoors` | 345–365 | above | Camera to the entrance (2 s) → doors open for as long as their sound lasts (2.4 s; owner, 2026-12-27) → camera moves inside (`CAMERA_ENTRY_S`, 3 s). `fade_out` starts with the doors and its speed is set so that it ends with the camera (5.4 s). |
| `_on_transition_animation_finished` | 367–369 | `transition.animation_finished` | Rewinds `transition`, calls `SceneManager.go_to_finalScene()`. |

Unused declarations remaining in `main.gd`: `symbolsInRow`/`isymbol` in `_addVases` (`quitButton` is used since Task 16 by `_set_input_locked`). No debug `print`s are left. [Code] (B18)

## 5. Signals and event connections

Connections declared in scene files: [Code]

| Scene | Signal | Target |
|---|---|---|
| `main.tscn` | `timerPlay.timeout` | `main._on_timer_play_timeout` |
| `main.tscn` | `transition.animation_finished` | `main._on_transition_animation_finished` |
| `vase.tscn` | `Area3D.input_event` | `vase._on_area_3d_input_event` |
| `UI.tscn` | 4 × `pressed` (random, delete, reset, quit) | `UI._on_*_pressed` |
| `UI_finalScene.tscn` | 2 × `pressed` (reset, quit) | `UI._on_*_pressed` |

Connections made in code: [Code]

- `main.gd`: 3 `EventBus` signals; `guardian/nimGuardian/AnimationPlayer.animation_finished`; in `_play()`, `timerSymbolsOff.timeout → _on_timer_symbols_off_timeout.bind(endGame)` on **every solver turn**, one-shot (`CONNECT_ONE_SHOT`, B14); `finished` of the camera tweens (lambdas).
- `finalScene.gd`: `EventBus.Reset`; `finished` of the camera tween → `_show_reset_button`. `sceneManager.gd`: `EventBus.Quit`.
- `UI.gd` (only in `UI.tscn`): `value_changed` of the two sliders → `Settings.set_volume`; `pressed` of every button except reset, delete and quit, and `tab_clicked` → the button sound.
- `await lastPutOut.fire_out` in `_symbolsPlayerDelete` (one-shot wait on a vessel signal).

## 6. Turn sequence (event flow)

```mermaid
sequenceDiagram
  participant U as User
  participant V as vase.gd
  participant UI as UI.gd
  participant EB as EventBus
  participant M as main.gd
  participant G as Guardian AnimationPlayer
  U->>V: tap active vessel
  V->>EB: SymbolSelected(vase)
  EB->>M: _symbolSelected (green outline, deselect other rows)
  U->>UI: press delete
  UI->>EB: SymbolsPlayerDelete
  EB->>M: _symbolsPlayerDelete (fires fade out, input disabled)
  alt board empty
    V-->>M: fire_out (≈ 1.0 s, last vessel)
    M->>M: _end_game("playerWin")
  else
    M->>M: timerPlay 1.3 s → _play() (red outline, fires fade out)
    M->>M: timerSymbolsOff 1.3 s → outlines off, input enabled
    opt board empty
      M->>M: _end_game("playerLose")
    end
  end
  M->>G: camera tween 1 s → play(playerWin / playerLose)
  G-->>M: animation_finished(name)
  M->>M: if playerWin → _tweendoors → fade_out → SceneManager.go_to_finalScene()
```

Measured headless (2026-12-17): on a win, before Task 15 (1.5 s fade; since Task 15 the fire is out about 0.5 s sooner and everything after it moves earlier by the same amount): `fire_out` at +1.49 s, camera at +1.50 s, `playerWin` at +2.50 s; the final scene appears about 13.5 s after the winning move. Input is locked from +0.04 s until the final scene starts (+13.0 s). On a loss, input is locked from the player’s last move until `playerLose` ends (+7.1 s). [Test]

## 7. Game state machine (as implemented)

There is no explicit state variable. The state is implicit in the timers, the root viewport's input flag and the vessels' `is_lit()` flags. The equivalent state machine is: [Code] / [Inferred]

```mermaid
stateDiagram-v2
  [*] --> PlayerTurn: _ready → _reset
  PlayerTurn --> PlayerTurn: tap active vessel (select/deselect)
  PlayerTurn --> SolverWait: delete (≥1 selected) / input disabled
  PlayerTurn --> WinFade: delete empties the board / input disabled
  WinFade --> GuardianWin: fire_out (input stays disabled)
  SolverWait --> SolverShow: timerPlay 1.3 s / _play()
  SolverShow --> PlayerTurn: timerSymbolsOff 1.3 s / input enabled
  SolverShow --> GuardianLose: timerSymbolsOff 1.3 s, board empty
  GuardianLose --> LossShown: playerLose finished / input enabled
  LossShown --> PlayerTurn: reset
  GuardianWin --> DoorsAndFade: playerWin finished
  DoorsAndFade --> FinalScene: fade_out finished / go_to_finalScene
  FinalScene --> PlayerTurn: reset / go_to_main (new main instance)
  FinalScene --> [*]: quit (Android: background)
```

Input locking: `_set_input_locked()` (Task 16) sets `get_tree().get_root().set_disable_input()`, which blocks **all** input including the UI buttons, and disables exit, reset and settings (Task 18) at the same time so they look dark; Android Back still works (it is a notification, not an input event). It is set when the player commits a move. It is enabled again by `_symbolsEmittingOff()` when the game goes on (about 2.6 s per solver turn), by `_guardianAnimationFinished()` when `playerLose` ends, and by `SceneManager._change_to()` when the final scene starts (the final scene has its own buttons). [Code] [Test]

B5 fixed (Task 12, 2026-12-17): because input stays locked during the whole end-of-game sequence, a reset cannot overlap it. The owner checked in the editor that the buttons do nothing during the animations. [Code] [Test]

### 7.1 Scene switching

1. At start, the engine instantiates `main.tscn`; `SceneManager` has already preloaded both scenes. [Code]
2. On a win, `go_to_finalScene()` → `change_scene_to_packed(FINAL_SCENE)`: `main` is freed with its connections; `finalScene._ready()` builds its UI, plays `fade_in` and starts the 8 s camera move. [Code] [Test]
3. Reset in the final scene → `go_to_main()`: a new `main` is built from the cached `PackedScene` (29 ms on PC). [Test]
4. A second win runs the final scene's `_ready()` again (B6 fixed). [Test]
5. Quit anywhere → `SceneManager.quit_app()` only (B3 fixed). [Test]

## 8. Animation systems

| System | Where | Used for | Label |
|---|---|---|---|
| `AnimationPlayer` | `main/transition` | `fade_out` (black overlay; 5 s, slowed by `_tweendoors` to last as long as doors and camera) before the final scene; `fade_in` (3 s) and `RESET` exist but are not played in `main`. | [Code] |
| `AnimationPlayer` | `guardian/nimGuardian/AnimationPlayer` | Facial animations (blend shapes) + head rotation. | [Code] |
| `AnimationPlayer` | `finalScene/transition` | `fade_in` (2 s). | [Code] |
| `Tween` (code) | `finalScene.gd` | Camera move (8 s, `TRANS_SINE`), fade-in of the reset button. | [Code] |
| Shader + `_process` | `finalSceneLook.gd`, `fountain_sparkles.gdshader` | Rising sparkles. | [Code] |
| `Tween` (code) | `main.gd` | Camera moves (`TRANS_BACK`/`TRANS_CIRC`), door opening/closing. | [Code] |
| Shader + `_process` | `vase.gd`, `quadMeshShader.gdshader` | Fire movement and the 1.0 s dissolve when a fire is lit or put out. | [Code] |

Tweens are created with `create_tween()` and are neither stored nor killed; since the input lock (B5) no reset can overlap them. [Code]

## 9. Asset loading and instantiation

- `preload` when the autoload starts: `main.tscn` and `finalScene.tscn` (`SceneManager`), so both scenes are in memory for the whole session. [Code]
- `preload` in `Audio`: the 8 sounds and the 2 music tracks (Task 21). [Code]
- `preload` in scripts: `vase.tscn` and `UI.tscn` (main), `UI_finalScene.tscn` (final scene). [Code]
- Static instances in `main.tscn`: `temple`, `stairs`, `guardian`. The scene files now total 8.6 MB of text (8.3 MB of it the Guardian), against ≈ 309 MB on 2026-12-05. The export converts them to binary. [Code]
- Cold start on the A11: 5.3–5.5 s (2026-12-17). [Test]
- No threaded loading (`ResourceLoader.load_threaded_request` is not used); not needed at this start-up time. [Code]
