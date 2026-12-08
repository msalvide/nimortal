# 02 — Godot architecture

Language: **English** · [Español](../es/02_godot_architecture.md) · [Index](README.md)

## 1. `project.godot`

| Section | Key | Value | Meaning | Label |
|---|---|---|---|---|
| application | `config/name` | `"nim_v04"` | Internal name (differs from the provisional name "Nimortal"). | [Code] |
| application | `run/main_scene` | `res://scenes/main.tscn` | Start scene. | [Code] |
| application | `config/features` | `"4.5", "Mobile"` | Godot 4.5, Mobile renderer. | [Code] |
| application | `config/icon` | `res://icon.svg` | Default Godot icon. | [Code] |
| application | `config/version` | *(absent)* | The version "0.1.1" of `appStatus.md` is not recorded in the project. | [Code] |
| autoload | `EventBus` | `*res://scripts/EventBus.gd` | Singleton (`*` = global variable enabled). | [Code] |
| autoload | `SceneManager` | `*res://scripts/sceneManager.gd` | Singleton. | [Code] |
| display | `window/size/viewport_width/height` | 1280 × 720 | Base resolution, landscape. | [Code] |
| display | `window/stretch/mode` | `viewport` | The whole frame is rendered at 1280×720 and then scaled to the window/screen. | [Code] |
| rendering | see document 04 | | | |
| input | *(no `[input]` section)* | | No custom input actions; input is read directly as mouse events. | [Code] |
| physics | *(no section)* | defaults | Only used for mouse picking of `Area3D` (object picking is on by default). | [Code] / [Inferred] |
| audio | *(no section)* | defaults | There is no audio in the project (no `AudioStreamPlayer`, no audio files). | [Code] |

The engine executable recorded in `.godot/editor/project_metadata.cfg` is `Godot_v4.5.1-stable_win64.exe`. [Code]

There is **no `export_presets.cfg`** and no `android/` directory: no export target has been configured yet. [Code]

## 2. Autoloads

### 2.1 `EventBus` (`scripts/EventBus.gd`)

A `Node` that only declares signals:

| Signal | Emitted by | Connected to | Payload |
|---|---|---|---|
| `SymbolSelected(symbol)` | `vase.gd` (left click on a vessel's `Area3D`) | `main._symbolSelected` | the vessel root node |
| `RandomButton(item)` | `UI.gd` (`randomButton.pressed`) | `main._randomButton` | the button |
| `SymbolsPlayerDelete(item)` | `UI.gd` (`deleteButton.pressed`) | `main._symbolsPlayerDelete` | the button (unused) |
| `GuardianAnimationFinished(item)` | `nimGuardian.gd` (`AnimationPlayer.animation_finished`) | `main._guardianAnimationFinished` | animation name |
| `Reset()` | `UI.gd` (`resetButton.pressed`, both UIs) | `main._reset` **and** `finalScene._reset` | — |
| `Quit()` | `UI.gd` (`quitButton.pressed`, both UIs) | `main._quit` **and** `finalScene._quit` | — |

All connections are made in code in `_ready()` and are **never disconnected**. [Code] Consequences are analysed in section 7 and in document 05.

### 2.2 `SceneManager` (`scripts/sceneManager.gd`)

- Keeps `main_instance`, `finalScene_instance` and `current_scene`. [Code]
- In `_ready()` it stores `get_tree().current_scene`, but at that moment `main_instance` is still `null`; the main scene started by the engine is therefore not recorded as `main_instance`. [Code]
- `go_to_finalScene()`: loads/instantiates `finalScene.tscn` once, **removes** the current scene from the tree with `remove_child` (it is **not freed**), adds the final scene and sets `get_tree().current_scene`. [Code]
- `go_to_main()`: the first time, `main_instance` is `null`, so it **instantiates a second, new `main.tscn`** instead of reusing the detached original main scene. [Code] (Details and consequences in section 7.)

## 3. Scenes and node hierarchies

### 3.1 `main.tscn` (root `main`, `Node3D`, script `main.gd`)

```text
main (Node3D) ─ main.gd
├── mountainEntry (MeshInstance3D, QuadMesh 1.2×2.725, at (5.6, 4.2, 0.1), rotated 90° on Y)
│   └── entryLight (MeshInstance3D, thin QuadMesh, emissive material, emission Color(2,2,2))
├── pilonoTemple (instance of pilono.tscn, scale 1.5, at (6.175, 4.511, 0.1))
├── mountain (instance of mountain.tscn)
├── stairs (instance of stairs.tscn, at (11.628, 1.54, 0))
├── guardian (instance of guardian.tscn, scale 1.5, at (7.4, 8, 0))
├── floor (instance of floor.tscn, at (10.607, 0, 0))
├── symbols (Node3D)                      ← the 34 vessels are added here at runtime
├── timerPlay (Timer, 1.3 s, one-shot)    → main._on_timer_play_timeout
├── timerSymbolsOff (Timer, 1.3 s, one-shot; connected in code)
├── DirectionalLight3D  (0.5 lux, shadows, max distance 5)
├── DirectionalLight3D2 (1.0 lux, shadows, max distance 70)
├── DirectionalLight3D3 (0.7 lux, no shadows, pointing straight down)
├── CanvasLayer                           ← UI.tscn is added here at runtime
├── Camera3D (current, FOV 12°, at (71, 14, 0), looking towards −X and 10° down)
├── transition (AnimationPlayer: RESET, fade_in, fade_out) → main._on_transition_animation_finished
│   └── ColorRect (black, 2550×1440, hidden)
└── vase (instance of vase.tscn at (16.076, 1.994, 0))   ← extra vessel, see note
```

[Code] Note on the last node: an extra vessel instance exists directly under `main`, outside `symbols`. It sits in the centre gap of the third row seen from the camera (row index 2) and is never lit. Clicking it emits `SymbolSelected`, and `_symbolSelected` then looks for `symbols/vase/...`, which does not exist → script error. [Code] / [Inferred] (document 05, B2).

Scene geometry: the temple is at x ≈ 6, the camera at x = 71 looking down the −X axis. The four rows of vessels climb the stairs towards the temple: code row 0 is the highest and closest to the temple (x ≈ 9.7–12.6, y = 3.66), code row 3 the lowest and closest to the camera (x ≈ 16.1–18.0, y = 1.5). [Code]

### 3.2 `vase.tscn` (root `vase`, `Node3D`, scale 0.75, script `vase.gd`)

```text
vase (Node3D) ─ vase.gd
└── Area3D                 input_event → vase._on_area_3d_input_event
    ├── CollisionShape3D   (ConvexPolygonShape3D)
    └── vaseFatuo (MeshInstance3D, 51,489 vertices / 102,396 triangles,
        │          surface_material_override/0 = StandardMaterial3D "marble_110")
        └── fatuo (instance of fatuo.tscn, y = 0.928, emitting = false)
```

- The material override is a **sub-resource without `resource_local_to_scene`**. In Godot, such resources are shared by every instance of the scene, so the 35 vessels (34 + the extra one) very probably share **one** material object. The code changes `emission`/`emission_enabled` on it to highlight a single vessel. [Code] / [Inferred] → document 05, B1.
- `vase.gd`: on `InputEventMouseButton` with left button pressed, emits `EventBus.SymbolSelected(self)`. Touch works through Godot's default "emulate mouse from touch". [Code] / [Inferred]

### 3.3 `fatuo.tscn` (root `fatuo`, `GPUParticles3D`)

400 particles, lifetime 3 s (overwritten by code), speed scale 1.5, box emission 0.4 × 0 × 0.4, upward direction, no gravity, curves for scale/velocity/rotation; draw pass = QuadMesh 0.7 × 0.5 with an unshaded, additive, particle-billboard material textured with `fatuoCircle.png`. [Code] The `emitting` flag of this node is also **the game's record of whether a vessel is active** (document 03).

### 3.4 `guardian.tscn` (root `guardian`, `Node3D`, script `nimGuardian.gd`; 227 MB)

```text
guardian (Node3D) ─ nimGuardian.gd
└── nimGuardian (MeshInstance3D, head mesh "guardian_FBHead_mesh_003", 51 blend shapes)
    ├── AnimationPlayer (root_node "../..", library: loseBack, playerLose, playerWin, winBack)
    ├── neckdress (MeshInstance3D)
    ├── helmet (MeshInstance3D)
    ├── neckdressSymbol (MeshInstance3D)
    └── helmetSign (MeshInstance3D)
```

- The 51 blend shapes use ARKit-style face names (`eyeBlinkLeft`, `jawOpen`, `mouthSmileLeft`, …). [Code]
- Animations (imported from the GLB): `playerLose` 3.5 s, `playerWin` 3.5 s, `loseBack` 1.5 s, `winBack` 1.5 s; each has one rotation track on `nimGuardian` plus one track per blend shape. [Code]
- Only `playerLose` and `playerWin` are played by the code; `loseBack`/`winBack` are never used. [Code]
- `nimGuardian.gd` forwards `animation_finished` as `EventBus.GuardianAnimationFinished(anim_name)`. [Code]

### 3.5 `pilono.tscn` (root `pilonoTemple`; 66 MB)

`pilono` (gate body) with six children `pilonoWL`, `pilonoSL`, `pilonoWR`, `pilonoSR`, `pilonoDL`, `pilonoDR`. Every part uses a `ShaderMaterial` with `texture_UV_transform.gdshader` and the `marble_55` texture set, each with its own UV offset/scale/rotation. `pilonoDL` and `pilonoDR` are the doors moved by `main.gd`. [Code]

### 3.6 Other scenery

| Scene | Content | Material | Label |
|---|---|---|---|
| `mountain.tscn` | `mountainWall` mesh (≈ 69k vertices) | StandardMaterial3D, `marble_cliff_05` | [Code] |
| `stairs.tscn` | `stairs` mesh | ShaderMaterial (UV shader), only albedo `marble_55_basecolor` set | [Code] |
| `floor.tscn` | box mesh 26.7 × 0.7 × 42.6 (scaled 1.5) | ShaderMaterial, `marble_cliff_05`, UV scale 10 | [Code] |
| `buttonBox.tscn` | unused mesh | default material | [Code] |

### 3.7 `UI.tscn` (root `UI`, `Control`, script `UI.gd`)

| Node | Type | Position (px, in the 1280×720 canvas) | Behaviour | Label |
|---|---|---|---|---|
| `HBoxContainer` | HBoxContainer | (480, 600)–(800, 700) | holds the three bottom buttons | [Code] |
| `randomButton` | TextureButton, **toggle** | in HBox | `pressed` → `EventBus.RandomButton` | [Code] |
| `deleteButton` | TextureButton, starts disabled | in HBox | `pressed` → `EventBus.SymbolsPlayerDelete` | [Code] |
| `resetButton` | TextureButton | in HBox | `pressed` → `EventBus.Reset` | [Code] |
| `light` (×3) | TextureRect, fully transparent | children of the three buttons | never changed by code | [Code] |
| `resultLabel` | Label, red, size 60, hidden | (500, 250) | text and visibility set by `main.gd` | [Code] |
| `quitButton` | TextureButton | (50, 50) | `pressed` → `EventBus.Quit` | [Code] |
| `settingButton` | TextureButton, toggle | **(2260, 50)** | no signal connected; outside the 1280-px-wide canvas, so not visible | [Code] / [Inferred] |

### 3.8 `finalScene.tscn` (root `finalScene`, `Control`, script `finalScene.gd`)

```text
finalScene (Control; offsets right −2550, bottom −1440)
├── transition (AnimationPlayer: RESET, fade_in 2 s)
│   └── VideoStreamPlayer (stream 0001-0240.ogv, autoplay, expand, ≈ 1314×733 px)
├── ColorRect (black; rectangle (639, 361)–(1919, 1081))
├── Timer (8 s, one-shot) → finalScene._on_timer_timeout
└── CanvasLayer           ← UI_finalScene.tscn is added here at runtime
```

- `UI_finalScene.tscn` reuses `UI.gd` and has only `resetButton` and `quitButton`. [Code]
- The black `ColorRect` used by `fade_in` covers only the area from (639, 361) to (1919, 1081), i.e. the lower-right part of a 1280×720 screen, so the fade-in probably covers only part of the video. [Code] / [Inferred]
- The timer pauses the video after 8 s although the video lasts 10 s (240 frames at 24 fps). [Code]

## 4. Scripts

| Script | Attached to | Lines | Summary |
|---|---|---|---|
| `EventBus.gd` | autoload | 8 | 6 signal declarations. |
| `sceneManager.gd` | autoload | 53 | Scene swapping (section 2.2). |
| `main.gd` | `main` | 345 | Game controller (documents 03 and this one). |
| `vase.gd` | `vase` | 6 | Click → `SymbolSelected`. |
| `nimGuardian.gd` | `guardian` | 5 | Animation finished → `GuardianAnimationFinished`. |
| `UI.gd` | `UI`, `UI_finalScene` | 13 | Buttons → `EventBus` signals. |
| `finalScene.gd` | `finalScene` | 31 | Builds UI, fade-in, 8 s timer, reset/quit handlers. |

`main.gd` function map:

| Function | Trigger | Does |
|---|---|---|
| `_ready` | scene ready | Connects 6 `EventBus` signals, instantiates `UI.tscn` into `CanvasLayer`, calls `_addVases()` and `_reset()`. |
| `_addVases` | `_ready` | Creates 34 `vase.tscn` instances at the hard-coded positions, names them `"1"`…`"34"`, sets metadata `row` and `selected`. |
| `_reset` | start, `Reset` | Clears data, closes the doors (tween 1 s), returns the camera (tween 0.5 s), switches all fires off, builds the default or random board, switches the chosen fires on, prints the nim-sum. |
| `_symbolSelected` | `SymbolSelected` | Toggles the selection of an active vessel, deselects other rows, enables/disables delete. |
| `_symbolsPlayerDelete` | `SymbolsPlayerDelete` | Applies the player's move, checks for a player win, otherwise starts `timerPlay`. |
| `_on_timer_play_timeout` | `timerPlay` (1.3 s) | Calls `_play()`. |
| `_play` | timer | The solver (document 03). |
| `_on_timer_symbols_off_timeout(end)` | `timerSymbolsOff` (1.3 s) | Ends the game if `end`, removes the red highlight, disconnects itself. |
| `_symbolsEmittingOff` | above | Disables emission on the solver's vessels; re-enables input. |
| `_end_game(c)` | win/lose | Re-enables input, sets the label text and shows it, starts the Guardian sequence. |
| `_activeGuardianAnimation(p)` | `_end_game` | Camera tween to the Guardian (1 s), then plays `playerWin`/`playerLose`. |
| `_guardianAnimationFinished(name)` | `GuardianAnimationFinished` | If `playerWin`: `_tweendoors()`. |
| `_tweendoors` | above | Camera to the entrance (2 s) → doors open + `fade_out` (5 s) → camera moves inside (3 s, after the doors). |
| `_on_transition_animation_finished` | `transition.animation_finished` | Rewinds `transition`, calls `SceneManager.go_to_finalScene()`. |
| `_randomButton` | `RandomButton` | Toggles `randomButtonActive`, a variable that nothing reads. |
| `_quit` | `Quit` | `get_tree().quit()`. |

Unused declarations in `main.gd`: `symbolsInRow`, `isymbol` (in `_addVases`), `nRows`, `moveLabel`, `light`, `randomButtonActive` (written, never read), `quitButton` (assigned, never used). Several `print` debug statements remain. [Code]

## 5. Signals and event connections

Connections declared in scene files: [Code]

| Scene | Signal | Target |
|---|---|---|
| `main.tscn` | `timerPlay.timeout` | `main._on_timer_play_timeout` |
| `main.tscn` | `transition.animation_finished` | `main._on_transition_animation_finished` |
| `vase.tscn` | `Area3D.input_event` | `vase._on_area_3d_input_event` |
| `guardian.tscn` | `AnimationPlayer.animation_finished` | `guardian._on_animation_player_animation_finished` |
| `UI.tscn` | 4 × `pressed` (random, delete, reset, quit) | `UI._on_*_pressed` |
| `UI_finalScene.tscn` | 2 × `pressed` (reset, quit) | `UI._on_*_pressed` |
| `finalScene.tscn` | `Timer.timeout` | `finalScene._on_timer_timeout` |

Connections made in code: the 6 `EventBus` connections of `main.gd`, the 2 of `finalScene.gd`, and in `_play()` a connection `timerSymbolsOff.timeout → _on_timer_symbols_off_timeout.bind(endGame)` created on **every solver turn** and removed by the handler. Disconnecting with the unbound callable works because Godot compares the base callable of a bound callable. [Code] / [Inferred]

## 6. Turn sequence (event flow)

```mermaid
sequenceDiagram
  participant U as User
  participant V as vase.gd
  participant UI as UI.gd
  participant EB as EventBus
  participant M as main.gd
  participant G as Guardian
  U->>V: click active vessel
  V->>EB: SymbolSelected(vase)
  EB->>M: _symbolSelected (toggle, deselect other rows)
  U->>UI: press delete
  UI->>EB: SymbolsPlayerDelete
  EB->>M: _symbolsPlayerDelete (fires off, input disabled)
  alt board empty
    M->>M: _end_game("playerWin")
  else
    M->>M: timerPlay 1.3 s → _play() (solver highlights red, fires off)
    M->>M: timerSymbolsOff 1.3 s → highlight off, input enabled
    opt board empty
      M->>M: _end_game("playerLose")
    end
  end
  M->>G: camera tween 1 s → AnimationPlayer.play(playerWin/playerLose)
  G->>EB: GuardianAnimationFinished(name)
  EB->>M: if playerWin → _tweendoors → fade_out → go_to_finalScene()
```

## 7. Game state machine (as implemented)

There is no explicit state variable; the state is implicit in timers, the root viewport's input flag and the particle `emitting` flags. The equivalent state machine is: [Code] / [Inferred]

```mermaid
stateDiagram-v2
  [*] --> PlayerTurn: _ready → _reset
  PlayerTurn --> PlayerTurn: click active vessel (select/deselect)
  PlayerTurn --> SolverWait: delete (≥1 selected) / input disabled
  PlayerTurn --> PlayerWon: delete empties the board
  SolverWait --> SolverShow: timerPlay 1.3 s / _play()
  SolverShow --> PlayerTurn: timerSymbolsOff 1.3 s / input enabled
  SolverShow --> PlayerLost: timerSymbolsOff 1.3 s, board empty
  PlayerLost --> PlayerTurn: reset
  PlayerWon --> DoorsAndFade: playerWin animation finished
  PlayerWon --> PlayerTurn: reset (but the door sequence still starts later)
  DoorsAndFade --> FinalScene: fade_out finished / SceneManager.go_to_finalScene
  FinalScene --> PlayerTurn: reset / SceneManager.go_to_main (new main instance)
  FinalScene --> [*]: quit
```

Input locking: `get_tree().get_root().set_disable_input(true)` is called when the player commits a move; it blocks **all** input, including the UI buttons, until `_symbolsEmittingOff()` or `_end_game()` re-enables it (about 2.6 s per solver turn). [Code]

### 7.1 Scene switching in detail

1. At start, the engine instantiates `main.tscn` (call it *main A*). `SceneManager.current_scene = main A`; `main_instance = null`. [Code]
2. On a win, `go_to_finalScene()` detaches *main A* (not freed) and adds the final scene. *main A* keeps its `EventBus.Reset`/`Quit` connections. [Code]
3. In the final scene, **reset** emits `EventBus.Reset`. Handlers run in connection order: first *main A* `._reset()` (outside the tree), then `finalScene._reset()` → `go_to_main()`. Because `main_instance` is `null`, a **new** `main.tscn` (*main B*) is instantiated and added; its `_ready()` builds a fresh board. *main A* stays in memory, detached. [Code] / [Inferred]
4. In the final scene, **quit** emits `EventBus.Quit`: *main A* `._quit()` runs first and calls `get_tree()` while outside the tree, which returns `null` → error "Cannot call method 'quit' on a null value"; then `finalScene._quit()` calls `get_tree().quit()`. Running from the editor, the debugger stops on the first error, which looks like a crash. This is the most likely cause of the "quitButton crashes in finalScene" problem reported in `appStatus.md`. [Inferred] / [Unverified]
5. After returning to *main B*, the detached final scene and *main A* still receive `Reset`/`Quit`. A later win calls `go_to_finalScene()`, which **reuses** the existing final-scene instance: its `_ready()` does not run again, so the fade-in, the UI set-up and the 8 s timer are not repeated. [Code] / [Inferred]

## 8. Animation systems

| System | Where | Used for | Label |
|---|---|---|---|
| `AnimationPlayer` | `main/transition` | `fade_out` (5 s, black overlay 0→1) before the final scene; `fade_in` and `RESET` exist but `fade_in` is never played in `main`. | [Code] |
| `AnimationPlayer` | `guardian/nimGuardian/AnimationPlayer` | Facial animations through blend shapes + head rotation. | [Code] |
| `AnimationPlayer` | `finalScene/transition` | `fade_in` (2 s). | [Code] |
| `Tween` (code) | `main.gd` | Camera moves (`TRANS_BACK`/`TRANS_CIRC`), door opening/closing. | [Code] |
| `GPUParticles3D` | `fatuo` | Vessel fire. | [Code] |

Tweens are created with `create_tween()` and never stored or killed; a reset during a running sequence does not stop earlier tweens. [Code]

## 9. Asset loading and instantiation

- `preload` at script load: `vase.tscn` and `UI.tscn` (main), `UI_finalScene.tscn` (final scene). [Code]
- `load()` at runtime: `finalScene.tscn` and `main.tscn` in `SceneManager`. [Code]
- Static instances in `main.tscn`: `pilono`, `mountain`, `stairs`, `guardian`, `floor`, one `vase`. Loading `main.tscn` therefore parses ≈ 309 MB of text scene data (guardian 227 MB + pilono 66 MB + mountain 8.5 MB + vase 6.8 MB + small files). [Code] Its effect on start-up time is [Inferred] (document 04).
- No resource is loaded in the background (`ResourceLoader.load_threaded_request` is not used). [Code]
