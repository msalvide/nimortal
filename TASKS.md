# Task 1: Project Technical Analysis and Bilingual Documentation — Completed [x] (2026-12-05, v0.1.1)

Perform a comprehensive technical analysis of the existing project and produce accurate, detailed, bilingual technical documentation in English and Spanish.

The task consists exclusively of:

- Inspecting the existing project structure.
- Analyzing its source code, configuration, scenes, resources, and assets.
- Understanding and documenting its architecture and implementation.
- Verifying the actual behavior of the application against its documented specifications.
- Producing comprehensive technical documentation in both languages.
- Reporting inconsistencies, uncertainties, and potential technical issues.

This is an analysis and documentation task, NOT a development, refactoring, or maintenance task. No existing project files may be modified under any circumstances.

## Project Context

Read CLAUDE.md, appStatus.md and GODOT_ANDROID_PLAYBOOK.md before beginning the analysis. It contains preliminary information about the project, including:

- Project purpose and general functionality.
- Game rules and mathematical foundations.
- Core technology stack.
-General development conventions.

Treat this information as contextual guidance, not as unquestionable technical truth. All relevant statements must be verified against the actual implementation whenever possible. The existing project implementation takes precedence over preliminary descriptions when documenting current behavior. Do not silently correct or reinterpret discrepancies. Document them explicitly.

In particular, GODOT_ANDROID_PLAYBOOK.md contains lessons we have learned from our first app, `Join the Points!`, which we recently published on the `Play Store`.


## Game concept

The application implements a 3D version of the mathematical game Nim. The preliminary project description identifies:

- Four rows of vessels.
- Interactive selection and extinguishing of active vessels.
- Alternating turns between the human player and an automated solver.
- A solver based on the mathematical theory developed by Charles L. Bouton.
- A predefined starting configuration.
- A randomized starting configuration.

Analyze the actual implementation of these mechanics, including the mathematical algorithm, user interaction, game-state management, and rendering. Reference document: `Bouton-Nim_A_Game_with_a_Complete_Mathematical_Theory.pdf`. Analyze this document when available and relevant.

## Primary Objective

Produce a comprehensive technical reference for the existing application. The documentation must enable another developer to understand:

- What the application does.
- How its architecture is organized.
- How its components interact.
- How the game logic works.
- How the Nim algorithm is implemented.
- How the 3D environment is structured.
- How assets, scenes, materials, animations, and scripts are integrated.
- How the application is configured and executed.
- How the different project components depend on one another.
- What technical limitations, inconsistencies, or incomplete implementations currently exist.

The analysis must be sufficiently detailed to serve as a foundation for future maintenance, debugging, development, and architectural decisions.

## Strict File Protection Policy

THIS SECTION IS MANDATORY AND TAKES PRIORITY OVER ANY GENERAL DEVELOPMENT INSTRUCTIONS.

The existing project must be treated as read-only.

You are strictly prohibited from:

- Modifying existing source code.
- Editing existing Markdown or documentation files.
- Changing project configuration files.
- Modifying Godot scenes or resources.
- Modifying Blender files.
- Modifying models, textures, materials, shaders, rigs, or animations.
- Renaming, moving, or deleting existing files or directories.
- Reformatting or automatically correcting files.
- Updating dependencies or project versions.
- Importing or regenerating assets.
- Executing operations that may alter project files or metadata.
- Creating commits or modifying version-control history.
- Running automated formatters, migration tools, or code generators.

Do not use Godot or Blender operations that could trigger project imports, resource regeneration, metadata updates, or other persistent changes.

Do not execute project scripts or external commands unless their execution has been established to be strictly non-destructive.

When uncertain whether an operation could modify the project, do not execute it.

##  Authorized File Creation

The only permitted write operations are the creation of the new documentation files explicitly requested in this task.

Create the following directory structure if it does not already exist:

text
docs/
├── en/
└── es/

Only create new documentation files inside these directories.

Do not overwrite existing files.

If a proposed documentation filename already exists, stop and report the conflict rather than replacing its contents.

## Read-Only Verification

Before finishing, verify that no original project files have been modified. If the environment provides suitable read-only inspection capabilities, compare the original project state against its final state. Do not create verification artifacts outside the authorized documentation directories. Report any limitations that prevent complete verification.

## Project Structure

Identify and document:

- Directory hierarchy.
- File organization.
- Main application entry points.
- Core modules and subsystems.
- Resource organization.
- Naming conventions.
- Important dependencies.
- Relationships between project directories.

Identify the purpose of significant files and directories. Do not produce meaningless exhaustive descriptions of every generated or irrelevant binary file. Group similar assets when appropriate.

## Godot Architecture

Analyze the Godot project in detail.

Inspect:

- project.godot.
- Scenes and their hierarchies.
- Nodes and their responsibilities.
- Scripts attached to nodes.
- Autoloads and singletons.
- Resources and external resource references.
- Input mappings.
- Rendering configuration.
- Physics configuration, if applicable.
- Audio systems, if applicable.
- UI components.
- Animation systems.
- Signals and event connections.
- Shader implementations.
- Asset loading and instantiation.

## Game Mechanics and Mathematical Logic

Analyze the actual implementation of the Nim game.

Document:

- Board representation.
- Vessel representation.
- Number of rows and their capacities.
- Active and inactive states.
- Selection rules.
- Turn management.
- Player actions.
- Solver actions.
- Win and end-game conditions.
- Default board configuration.
- Random board generation.
- Invalid action handling.

Analyze the mathematical algorithm based on Bouton's theory. In particular, investigate:

- How the board state is represented mathematically.
- How safe and unsafe states are determined.
- How the solver identifies winning moves.
- How the solver selects a move when multiple valid moves exist.
- What happens when the current board is already in a safe state.
- How the algorithm handles terminal states.

Explain the relationship between the mathematical theory and its implementation in code. Use mathematical notation and examples where appropriate. Verify all mathematical claims against the actual implementation. Explain how the main scenes and subsystems interact. Document important node hierarchies where useful.

## Configuration and Dependencies

Identify:

- Engine versions.
- External libraries and plugins.
- Project settings.
- Rendering settings.
- Input configuration.
- Platform-specific settings.
- External tools required by the project.

Document the known requirements for opening and running the application. Do not install, update, or modify dependencies.

##  Recommendations

Provide recommendations for future investigation, maintenance, or development. Recommendations must remain strictly advisory. No implementation work is authorized.

## Bilingual Documentation Requirements

English and Spanish documentation must be equivalent in:

- Technical accuracy.
- Structure.
- Completeness.
- Detail.
- Examples.
- Diagrams and references.

Use consistent technical terminology throughout both versions.
## Result (Task 1)

- Bilingual documentation in `docs/en/` and `docs/es/` (README + 01–05).
- Read-only check: SHA-256 of all 1,716 project files identical before and after.
- Solver checked by simulation on all 8,100 boards: no failures.
- User answers to the findings: `05_issues_and_recommendations_response.md` (decisions recorded in `ongoing_conversation.md`, 2026-12-08).

---

# Task 2: Put the project under version control (Git + GitHub) — Completed [x] (2026-12-08, v0.1.1)

## Origin

- B21 in `docs/en/05_issues_and_recommendations.md`: `.gitignore`/`.gitattributes` exist but the project is not a Git repository.
- Chosen by the user on 2026-12-08 (option A) as a safety net before the refactors (B3/B4, B5/B7) and the phone test (B9).

## Facts found (2026-12-08)

- Git 2.45.2 and Git LFS 3.5.1 installed; GitHub CLI (`gh`) not installed.
- No other project in `apps_projects/` is a Git repository yet.
- Files over GitHub's 100 MB per-file limit: `app/scenes/guardian.tscn` (227 MB), `Blender/Nimortal.blend` (136 MB), `Blender/Nimortal.blend1` (136 MB, Blender backup). Close to it: `app/glb/guardian/guardian.glb` (92 MB).
- `app/.gitignore` ignores `.godot/` (931 MB cache) and `/android/`. `app/.gitattributes` normalises line endings to LF.

## Decisions

- 2026-12-08 (user): Task 2 = option A.
- 2026-12-08 (user): one private repository per app under the personal GitHub account (no organization for now).
- 2026-12-08 (user): Git LFS for binary files (`.blend`, `.glb`, images, `.exr`, video, audio, fonts, `.pdf`, `.odt`), plus `guardian.tscn` and `pilono.tscn` until B9 shrinks them.
- 2026-12-08 (user): repository root = `Nim/` (game, Blender, docs and notes together).
- 2026-12-08 (user): commits use the GitHub noreply address (set in this repository's local Git config only).
- 2026-12-08: `*.blend1`, Android builds and signing keys are ignored; `app/.gitattributes` moved into the root `.gitattributes`.

## Steps

- [x] User: private email set on GitHub (noreply address given).
- [x] User: two-factor authentication on (confirmed 2026-12-08).
- [x] Decide the pending items above.
- [x] Create `.gitignore` / `.gitattributes` at the root (LFS rules).
- [x] `git init -b main`, `git lfs install --local`, first commit (203 files; 82 in LFS ≈ 745 MB; the rest ≈ 49 MB; largest non-LFS file `buttonBox.tscn` 40 MB, unused, see B19).
- [x] Create the GitHub repository (user, private `msalvide/nimortal`) and push (2026-12-08; 72 LFS objects, 724 MB).
- [x] Verify: fresh clone, all 203 files compared: identical except CRLF→LF in `appStatus.md` and `05_issues_and_recommendations_response.md` (expected normalisation); no LFS pointer left unresolved.
- [x] Document the Git workflow: decision 2026-12-08 (user) = A + C → `GODOT_ANDROID_PLAYBOOK.md` §9 (full workflow, reusable for every app) and a "Version control" rules section in `CLAUDE.md`.

## Result

- Private repository `https://github.com/msalvide/nimortal`, branch `main`, root `Nim/`, Git LFS for binaries and the two largest scenes.
- Root `.gitattributes` (LF + LFS) and `.gitignore` (Blender backups, Android builds, signing keys); `app/.gitattributes` removed (rule moved to root).
- Pushed and verified by fresh clone (203 files; only expected line-ending normalisation).
- Workflow documented: `GODOT_ANDROID_PLAYBOOK.md` §9, `CLAUDE.md` "Version control" section.
- Follow-ups for later tasks: shrink `guardian.tscn`/`pilono.tscn` (B9) and move them out of LFS; remove unused `buttonBox.tscn` 40 MB (B19); watch the LFS quota.

---

# Task 3: Scene management and quitting (B3, B4, B6, B10) — Completed [x] (2026-12-08, v0.1.1)

## Origin

- Chosen by the user on 2026-12-08 (option B of the Task 2 proposal).
- B3 (High): quit in the final scene errors; probable cause of the reported crash.
- B4 (Medium): `SceneManager` leaks detached scenes that stay connected to `EventBus`.
- B6 (Medium): the second visit to the final scene reuses the old instance (no fade-in, no timer).
- B10 (Medium): `get_tree().quit()` crashes on Android (playbook §3).
- User decision (2026-12-08): in the final scene, `quitButton` exits the app and `resetButton` returns to the initial screen.

## Analysis (2026-12-08, code read; not run)

- `sceneManager.gd` `_ready()` reads `get_tree().current_scene`, but autoloads are ready before the main scene is added, so it is `null`. The original `main` is never registered: the first `go_to_main()` creates a **second** `main`.
- Scenes are removed with `remove_child()` and never freed. Their `EventBus` connections (`Reset`, `Quit`, `SymbolSelected`, …) stay active while detached.
- Quit in the final scene: `EventBus.Quit` reaches the detached `main` first (connected earlier); `main._quit()` calls `get_tree()` → `null` outside the tree → error; then `finalScene._quit()` quits.
- Reset in the final scene: the detached original `main` also runs `_reset()` (tweens on a node outside the tree → errors).
- Quit is handled in two places (`main.gd`, `finalScene.gd`), both with `get_tree().quit()`.
- Android Back: `quit_on_go_back` is not set (default `true`) → Godot quits → same Android crash path as B10.
- *Join the Points!* fix to reuse: `AndroidRuntime.getActivity().moveTaskToBack(true)` on Android, `get_tree().quit()` elsewhere; `quit_on_go_back = false` and Back handled in `_notification(NOTIFICATION_WM_GO_BACK_REQUEST)`.

## Decisions

- 2026-12-08 (user): keep the game scene in memory (cached `PackedScene`), because returning from the final scene must not take as long as the first start-up.
- 2026-12-08 (user's concern about load time; recorded as accepted): switch scenes with Godot's `change_scene_to_packed()` (option A) **with** the cached scene. Gate: if returning to the game is still slow when measured, fall back to option B (keep the instance alive) — user decides.
- 2026-12-08 (user): quit handled in one place (`SceneManager`): Android → `moveTaskToBack(true)`; other platforms → `get_tree().quit()`.
- 2026-12-08 (user): Android Back = same as the quit button (no confirmation for now); `quit_on_go_back = false`.
- 2026-12-08 (user): runtime tests run by the user in the Godot editor (option i); install a debug build on a phone as soon as possible (also to compare the particle fire with the shader fire) → next task candidate.

## Steps

- [x] `sceneManager.gd`: cached `PackedScene`s, `change_scene_to_packed()`, single `quit_app()`, Back button handler; TEMPORARY timing prints (start-up and return to the game).
- [x] `main.gd`, `finalScene.gd`: removed their own `Quit` handlers.
- [x] `project.godot`: `application/config/quit_on_go_back=false`.
- [x] User: runtime checklist in the editor, 2026-12-08 (log `app_start.txt`): quit in game OK; video stops at 8 s; reset in final scene OK; second win OK (B6 fixed); lose + reset OK; return to the game **29 ms** → gate passed, option A kept. Quit in the final scene not testable: button invisible (see B23).
- [x] B23 (found in the test): `UI_finalScene.tscn` still pointed to deleted `quitNormal.png`/`quitPressed.png` (renamed to `exit*` for B8; only `UI.tscn` had been updated) → quit button with no texture. Fixed: now `exitNormal.png`/`exitPressed.png`.
- [x] User: re-test quit in the final scene (B3): works, no errors (2026-12-08).
- [x] Temporary timing prints removed.
- [x] Commit and push.

## Decisions on findings from the test

- 2026-12-08 (user): B22 (on a player win the camera moves before the last fires go out) → goes to Task C (reset cancels end-of-game sequences), because the new delay must also be cancellable by reset.
- 2026-12-08 (user): final-scene reset button not horizontally centred → later UI task (with `settingButton` and B15).
- 2026-12-08 (user): next task = debug build on a phone (start-up measurement, particle fire vs shader fire).

## Result

- B3, B4, B6 fixed and verified in the editor (PC). B10 and Android Back implemented, **not verified on a device** (next task).
- `SceneManager`: both scenes cached, `change_scene_to_packed()`, single `quit_app()`; return to the game 29 ms on PC.
- B23 fixed (final-scene quit button images).
- Measured on PC (GTX 1080): start-up to first frame 29 s, ≈ 21 s of it loading `main.tscn` (B9).
- Also in the commit: the Godot editor had re-saved `UI.tscn`, `UI_finalScene.tscn` (UIDs now match the `.import` files → the "invalid UID" warnings should be gone) and `fatuo.tscn` (Curve limits in the Godot 4.5 format; same values).
- Open, recorded for later tasks: B22 (Task C), reset button centring (UI task), GDScript warnings (B18).

---

# Task 4: First debug build on an Android phone — Completed [x] (2026-12-08, v0.1.1)

## Origin

- User decision 2026-12-08 (Task 3): install a debug build as soon as possible.
- Goals: measure start-up and frame rate on a phone (B9: 29 s start-up on PC); check quit and Back on Android (B10, Task 3 code not verified on a device); compare the particle fire (`vase.tscn`, `GPUParticles3D`) with the shader fire (`vase_alternative.tscn`).

## Facts found (2026-12-08)

- No `export_presets.cfg` yet. Godot 4.5.1 export templates installed; Godot 4.5 editor settings already have JDK 17, Android SDK and the debug keystore (set up for *Join the Points!*). Godot 4.7.2 is also installed (*Join the Points!* was built with 4.7.x).
- `adb` works; no phone connected at the time.
- `vase_alternative.tscn` (shader fire) has a `MeshInstance3D` named `fatuo`, not `GPUParticles3D`: `main.gd` (`emitting`, `lifetime`) cannot use it without code changes.
- Renderer: `mobile` (Forward Mobile, Vulkan). Playbook recommends `gl_compatibility` for low-end phones.

## Decisions

- 2026-12-08 (user): package `com.msalvide.nimortal` (permanent once uploaded); test builds `com.msalvide.nimortal.debug`; fire test `com.msalvide.nimortal.firetest`.
- 2026-12-08 (user): stay on Godot 4.5.1 for this test (an upgrade to 4.7.x would be its own task).
- 2026-12-08 (user): two game builds, Mobile renderer vs Compatibility (`gl_compatibility`).
- 2026-12-08 (user): fires compared in a separate test scene (`app/tests/fire_compare/`), game code untouched.
- 2026-12-08 (user): no Gradle build template yet; plain debug APK.
- 2026-12-08: phone = Samsung Galaxy A11 (SM-A115M, Snapdragon 450 / Adreno 506, 2.9 GB RAM, Android 12, 720×1560) — the low-end phone used for *Join the Points!*.
- 2026-12-08: arm64-v8a only for the debug builds — **wrong**: the A11 runs 32-bit Android (`armeabi-v7a` only); corrected the same day. The store build needs both. Renderer and fire test selected with custom feature tags (`compat`, `firetest`) that override `rendering/renderer/rendering_method` and `application/run/main_scene` — one project, four presets.

## Steps

- [x] `app/tests/fire_compare/` scene + script: 35 vessels at the game positions, game camera and lights; buttons Particles / Shader / No fire; average fps and worst frame every 3 s on screen and in the log.
- [x] `project.godot`: `run/main_scene.firetest`, `renderer/rendering_method.compat`, `textures/vram_compression/import_etc2_astc=true` (required by Android; triggers a re-import of textures).
- [x] `export_presets.cfg`: 4 presets (game Mobile, game Compatibility, fire test Mobile, fire test Compatibility).
- [x] User: close the Godot editor (headless export and the editor must not run on the same project at the same time).
- [x] Headless import (4 min, ETC2/ASTC) and export of the 4 APKs to `build/`. Fixes on the way: A11 is 32-bit → presets switched to armeabi-v7a; fire-test filter lists the vessel scenes explicitly; 4th test mode "Vessels, no fire".
- [x] Install on the A11; measure cold start, frame rate, quit and Back (B10): results in `ongoing_conversation.md` 2026-12-08.
- [x] User: look at both fires on the phone (2026-12-08): particles look really bad; shader fire appears rotated on some vessels (the random Y rotation of each vessel reaches the billboard; see B24).
- [x] Record the results; decide renderer and fire.

## Decisions on the results

- 2026-12-08 (user): renderer = Compatibility (`gl_compatibility`) for the game.
- 2026-12-08 (user): the particle fire is rejected (looks bad on the phone, < 10 fps); the shader fire is the way forward (to be confirmed once B24 is fixed).
- 2026-12-08 (user): next task = frame rate on phones (B9).

## Result

On the Galaxy A11 (32-bit Android, Adreno 506):
- Cold start: Compatibility 9.2 s, Mobile 16.8 s (PC editor 29 s: the export converts text scenes to binary).
- Game frame rate: Compatibility 2–3 fps, Mobile 1–2 fps — unplayable.
- Fire test (34 vessels), Compatibility: empty 60 fps, vessels without fire 37, shader fire 29, particle fire 7.5. Mobile renderer about half in every case.
- B10 verified on the device: quit button and Back → background, no crash.
- Debug APK 481 MB (unused assets included, B19); Play limit for the base download is 200 MB.
- Triangle counts (from the scene files): Guardian ≈ 1.81 M, temple (`pilono`) ≈ 1.32 M, mountain ≈ 0.26 M, vessels 34 × 4,352 ≈ 0.15 M → ≈ 3.5 M triangles, drawn again for each of the 2 shadow-casting lights.
- New defect B24: the shader-fire billboard (`quadMeshShader.gdshader`, `VERTEX = mat3(INV_VIEW_MATRIX) * VERTEX`) is applied before the model transform, so the vessel's random Y rotation (and scale) still rotates the flame.
- Playbook lessons to add: the A11 is 32-bit; "selected scenes" export does not follow script `preload`s; `--print-fps` can be passed with `am start ... --esa command_line_params --print-fps`; Godot's `.tscn` load time in the editor is not the exported start-up time.

---

# Task 5: Frame rate on phones — measure what costs what (B9) — Completed [x] (2026-12-08, v0.1.1)

## Origin

- Task 4 (2026-12-08): the game runs at 2–3 fps on the Galaxy A11 (Compatibility renderer).
- User question (2026-12-08): why is a static scene with few elements so heavy?

## Decisions

- 2026-12-08 (user): option A — measure first (one test build that switches parts off), then fix.
- 2026-12-08 (user): target = steady 30 fps on the Galaxy A11.
- 2026-12-08 (user): must stay readable: the Guardian's facial expression in the close-up (annoyed when he loses, i.e. the player wins; mocking smile when he wins); when the doors open, a thin vertical strip of light surrounded by darkness (not visible today, probably because the scene lights are too strong). Doors and glow can be basic meshes (cubes).
- 2026-12-08 (user, under consideration): redesign all visual elements as low-poly from the start, keeping the story.

## Steps

- [x] `app/tests/perf_probe/`: runs the real `main.tscn` and measures 14 configurations automatically (5 s each, after 2 s settling); feature tag `perfprobe`; preset "Android perf probe - Compatibility" (package `.debug`).
- [x] Run on the A11 (results below).
- [x] Decide the direction: 2026-12-08 (user) = low-poly redesign of the visuals (option a), following `docs/en/06_art_budget.md`; the user models in Blender, each new asset is checked with the perf probe.
- [x] Budget sheet `docs/en/06_art_budget.md`; playbook §10 with the lessons of Tasks 4–5.

## Result (measurement, Galaxy A11, Compatibility, 2026-12-08)

| Configuration | fps | ms/frame | saved vs full |
|---|---|---|---|
| Full scene | 2.4 | 417 | — |
| No Guardian | 2.6 | 385 | ≈ 30 ms |
| No temple | 2.6 | 385 | ≈ 30 ms |
| No mountain | 3.7 | 270 | ≈ 145 ms |
| No stairs + floor | 2.4 | 417 | ≈ 0 |
| No vessels | 3.4 | 294 | ≈ 125 ms |
| Vessels without fire (particles off) | 3.1 | 323 | ≈ 95 ms |
| No shadows | 4.1 | 244 | ≈ 175 ms |
| 1 light, no shadows | 5.2 | 192 | ≈ 225 ms |
| No MSAA | 2.5 | 400 | ≈ 0 |
| 3D at 50 % resolution | 5.6 | 179 | ≈ 240 ms |
| Vessels + particle fire only | 9.2 | 109 | — |
| Vessels only, no fire, no shadows | 60 (vsync cap) | ≤ 17 | — |
| Nothing | 60 (vsync cap) | ≤ 17 | — |

Reading:
- The cost is **per pixel**, not per triangle: halving the 3D resolution saves more than half the frame; the Guardian and temple (3.1 M triangles, small on screen) cost ≈ 30 ms each; the mountain (0.26 M triangles, large on screen) costs ≈ 145 ms.
- **Lights and shadows** are the biggest single factor: 1 light without shadows saves ≈ 225 ms of 417.
- **Particle fire** ≈ 95 ms on its own. 34 vessels without fire and without shadows run at the 60 fps cap.
- MSAA makes no difference here.
- Correction to the chat explanation of 2026-12-08: triangle counts matter far less than lighting per pixel on this phone; they still matter for start-up time and APK size.

---

# Task 6: Shader fire in the game + B24 (billboard) — Completed [x] (2026-12-08, v0.1.1)

## Origin

- Task 4 (2026-12-08): particle fire rejected (looks bad on the phone, < 10 fps; ≈ 95 ms per frame on the A11). Shader fire chosen.
- B24 (found by the user on the phone): the shader flame turns with each vessel's random Y rotation.
- User decision 2026-12-08: this task next, while the user works on the low-poly art.

## Analysis (2026-12-08, code read)

- `main.gd` uses the particle node directly in 13 places: reads `fatuo.emitting` as the "lit" state (selection guard, end-of-game check after each move) and writes `emitting`/`lifetime` to light (4.5), extinguish with a fade (1.0) or extinguish at once on reset (0.1).
- `vase_alternative.tscn` (shader fire): `fatuo` is a `MeshInstance3D` quad with a local `ShaderMaterial` (dissolve per vessel); `vase_alternative.gd` animates `dissolve_amount` (1.5 s) and `fire_time`, and toggles the fire on click (test behaviour; the game needs `EventBus.SymbolSelected` instead, as in `vase.gd`).
- `vase_alternative.tscn` contains its own `Camera3D` and `DirectionalLight3D` (for running it alone): 34 instances would add 34 lights.
- Root scale: `vase.tscn` 0.8, `vase_alternative.tscn` 1.0 (same mesh, 4,352 triangles).
- B24 cause: `quadMeshShader.gdshader` does `VERTEX = mat3(INV_VIEW_MATRIX) * VERTEX` in model space; the model matrix (vessel rotation and scale) is applied afterwards.

## Proposed design

- The vessel script owns its fire: `set_lit(lit: bool, animate: bool)` and `is_lit() -> bool`. `main.gd` calls these instead of touching `fatuo` (13 places), so the game no longer depends on how the fire is drawn.
- Shader: billboard built from the model position (and scale) only, so the vessel's rotation no longer reaches the flame.

## Decisions

- 2026-12-08 (user): delete the particle vessel (`vase.tscn`, `vase.gd`, `fatuo.tscn`); Git keeps it in the history.
- 2026-12-08 (user): remove the preview `Camera3D` and `DirectionalLight3D` from `vase_alternative.tscn`.
- 2026-12-08 (user): billboard around the vertical axis only (flame always upright).
- 2026-12-08 (user): vessel scale 0.8 (as the particle vessel).
- 2026-12-08 (user): keep the 1.5 s fade for now; adjust after seeing it.
- 2026-12-08: the fire test (`app/tests/fire_compare/`, presets "fire test", override `run/main_scene.firetest`) removed with the particle vessel: it depended on it and its results are recorded in Task 4. Presets renumbered (0 game Mobile, 1 game Compatibility, 2 perf probe).

## Steps

- [x] `quadMeshShader.gdshader`: Y-axis billboard from the model position and scale (`MODELVIEW_MATRIX`, as Godot's "Y-Billboard") instead of `VERTEX = mat3(INV_VIEW_MATRIX) * VERTEX` (B24).
- [x] `vase_alternative.gd`: vessel API `set_lit(lit, animate)` / `is_lit()`; click emits `EventBus.SymbolSelected`; the fire quad is hidden once fully out (saves pixels); starts unlit.
- [x] `vase_alternative.tscn`: preview camera and light removed; root scale 0.8.
- [x] `main.gd`: uses `vase_alternative.tscn` and the vessel API (13 particle lines → 9 calls); reset puts fires out at once, moves fade them.
- [x] Particle vessel and fire test deleted.
- [x] Headless import + export without errors; runs on the A11 without errors, 3–4 fps (was 2–3; the scenery still dominates).
- [x] User check 1–3 (2026-12-08): flames upright OK; selection OK but "the game's response is slow" (to clarify); **player move put out every fire**: the fire `ShaderMaterial` was shared by all vessels ("Local to Scene" was set on the `QuadMesh`, not on the material; my wrong assumption). Fixed: `resource_local_to_scene = true` on `ShaderMaterial_2g6g0`.
- [x] User re-check on PC (2026-12-08): player move, solver move, win, lose, reset OK. Slow response only on the A11 (expected at 3–4 fps).
- [x] Phone: new build on the A11, screenshot via `adb exec-out screencap` (`build/a11_task6.png`): flames upright on all lit vessels, no errors in the log.
- [x] User: fade time (2026-12-08): not right yet — too "vertical" and a bit slow. Idea for a later task: faster fade plus a second, random mask in the shader, so random parts of the flame disappear while the bottom-to-top fade continues.
- [x] Solver's red on a safe board: user decision 2026-12-08 = same red and intensity as the winning move. `main.gd`: `Color(1, 0, 0)` and `emission_intensity = 0.20` in the random branch (also fixes B17).
- [x] Commit and push.
- Found during the test (not part of this task, recorded for later):
  - Solver's red highlight dimmer on a safe board: fixed in this task (see above).
  - Reset during the win sequence resets the board while the animations continue (B5). User decision 2026-12-08: the UI stays disabled until the final scene → Task C.
  - Black bars left and right on the phone: 16:9 game (1280×720, stretch aspect "keep") on a 19.5:9 screen → UI task.

## Result

- Shader fire in the game; particle vessel and fire test removed; B24 fixed (flames upright, checked on the A11 screenshot).
- Vessel API `set_lit()` / `is_lit()`: `main.gd` no longer touches the fire node.
- Bug found and fixed during the test: shared fire material (all fires went out together).
- Solver's red unified, B17 fixed.
- Later: fade look (faster, random mask); B5 decision for Task C (UI disabled until the final scene); black side bars (UI task); A11 still 3–4 fps until the art redesign.

---

# Task 7: Compatibility as the project's default renderer — Completed [x] (2026-12-17, v0.1.1)

## Origin

- User decision 2026-12-08 (Task 4): renderer = Compatibility (`gl_compatibility`); on the A11 it is ≈ 2× faster than Mobile and starts in 9 s instead of 17 s.
- Until now only the test builds switched to it (feature tag `compat`); the project default and the editor still use Mobile.
- User decision 2026-12-08: this task before Task C.

## Changes (planned)

- `project.godot`: `renderer/rendering_method="gl_compatibility"` and `renderer/rendering_method.mobile="gl_compatibility"` (the `.mobile` override defaults to `"mobile"` on phones); `config/features` "Mobile" → "GL Compatibility" (as the editor's own switch does); remove the `.compat` override (now redundant).
- Remove `anti_aliasing/quality/screen_space_aa=1` (FXAA): unavailable in Compatibility, it only logs "Screen space AA is currently unavailable on the Compatibility renderer". MSAA 2× stays (no measurable cost on the A11).
- `export_presets.cfg`: remove "Android debug - Mobile"; "Android debug - Compatibility" → "Android debug", no custom feature; perf probe keeps only `perfprobe`.

## Steps

- [x] User: close the Godot editor (it can overwrite `project.godot`). (2026-12-17: editor was closed when the changes were applied.)
- [x] Apply the changes (2026-12-17; `project.godot` and `export_presets.cfg` edited, preset 0 = "Android debug", preset 1 = "Android perf probe").
- [x] Export; check the log on the A11 says "Compatibility" with no AA error. (2026-12-17: log "OpenGL ES 3.2 ... - Compatibility - Adreno (TM) 506", no AA message. With the redesigned scene: 60 fps (V-Sync cap; was 2–3), cold start 8.3 s (`Start proc` → `reset`; was 9.2 s), debug APK 244 MB (was 481 MB). Note: this build already contained the redesign and the unfinished Task 8 code.)
- [x] User: open the editor (it restarts in Compatibility) and check the game on the PC. (2026-12-17: OK.)
- [x] Commit and push (`c2091a5`, fix-forward `6d039d4`, pushed 2026-12-17).

## Result

(pending)

---

# Task 8: Win sequence stuck after the Guardian's animation — Completed [x] (2026-12-17, v0.1.1)

## Origin

- User report 2026-12-17, after the low-poly redesign (no lights, baked textures, new temple, new Guardian): when the player wins, the Guardian's `playerWin` animation plays, then nothing; the doors should open and the final scene should follow.

## Analysis (2026-12-17, files read; not run)

- Break 1: the rebuilt `scenes/guardian.tscn` had lost the `nimGuardian.gd` script and the `animation_finished` connection, so `EventBus.GuardianAnimationFinished` never fired. The user restored both in the scene on 2026-12-17 (option B).
- Break 2: `main.gd` still uses `$pilonoTemple/pilono/pilonoDL|DR` (the old temple) in `_tweendoors()` and `_reset()`; those nodes no longer exist (new path `$temple/temple/templeDL|DR`). The door tween would fail even with break 1 fixed; a reset after a win would fail too.

## Decisions

- 2026-12-17 (user): Guardian wiring restored in the scene (option B); Claude may switch to option A (`main.gd` connects to the Guardian's AnimationPlayer itself, robust to re-exports from Blender) if judged better.
- 2026-12-17 (user): the Blender clips "win"/"lose" map to `playerLose`/`playerWin` in Godot on purpose (named from the Guardian's side).
- 2026-12-17 (user): task order: Task 8 (this), Task 9 (clean-up: unused files, dead code, perf probe), Task 10 (documentation EN/ES + `appStatus.md`).

## Steps

- [x] Fix break 2 in `main.gd` (temple door paths): `_tweendoors()` and `_reset()` use `$temple/temple/templeDL|DR`.
- [x] Guardian wiring: option A (user 2026-12-17). `main.gd` `_ready()` connects `$guardian/nimGuardian/AnimationPlayer.animation_finished`; script and connection removed from `guardian.tscn` (`load_steps` 19 → 18); `nimGuardian.gd` and `EventBus.GuardianAnimationFinished` deleted.
- [x] Headless check (Godot 4.5.1, throwaway scripts in the scratchpad, not in the project): `playerWin` → camera to the entry → doors open (templeDL z 0.21 → 0.51) → `finalScene` at 13.5 s; reset from the final scene → `main` with doors closed; `_reset()` with open doors closes them. No errors. Not checked: the look (door travel, camera framing) — headless draws nothing.
- [x] User: win a game in the editor; doors open, final scene follows; reset from the final scene works. (2026-12-17: all OK.)
- [x] Commit and push: user chose one commit for the redesign + Task 8 (`44dadde`, pushed 2026-12-17).
- [x] B22 (moved here from Task C at the user's request, 2026-12-17): on a player win the Guardian's animation starts while the last fires are still going out; it must wait until the last vessel is out, as on a loss.
  - Decision (user, 2026-12-17): option a — wait for the real end of the fade. `vase.gd` emits `fire_out` when an animated put-out ends; `_symbolsPlayerDelete()` awaits it on the last vessel of the winning move before `_end_game("playerWin")`. Input stays disabled during the wait. The loss path keeps its 1.3 s timer (user: looks right).
  - Headless check: fire out at +1.49 s, camera starts at +1.50 s, `playerWin` at +2.50 s (before: all at +0 s).
- [x] Separate, by the user: the light mesh of the mountain entry (source of eternal life) must be visible when the doors open. (Done by the user 2026-12-17, commit `9d6d901`.)
- [x] User: win a game in the editor and check that the Guardian waits for the last fire. (2026-12-17: OK, looks good.)
- [x] Commit and push (B22): `0d15d9d`, pushed 2026-12-17.

## Result

- Win sequence works again: Guardian → camera to the entry → doors open (entry light visible, user fix) → final scene; reset from the final scene works.
- Option A: the Guardian scene carries no script; `main.gd` listens to its AnimationPlayer, so re-exports from Blender are safe.
- B22 fixed: on a win the end sequence waits for the last fire to go out (`fire_out` signal of `vase.gd`).
- Also in this task: the user's low-poly redesign committed (`44dadde`).

---

# Task 9: Low-poly Guardian with its facial animation — Completed [x] (2026-12-17, v0.1.1)

## Origin

- Review of 2026-12-17: the Guardian head had ≈ 144 k triangles and 52 shape keys (budget in `docs/en/06_art_budget.md`: 10–20 k); `guardian.tscn` was 116 MB of text, `nimGuardian.glb` 92 MB.
- User 2026-12-17: made `Blender/guardian.blend` (Guardian only, no textures, with its animations); asked Claude to reduce it in Blender if possible, else the mesh and animations would be replaced.

## Analysis (2026-12-17)

- One mesh, 72,003 vertices / 143,820 triangles, 51 ARKit shape keys + Basis; NLA actions `win`/`lose` (84 frames at 24 fps = 3.5 s) animate only 20 shape keys plus a head rotation.
- Method chosen after tests (renders compared in the chat): keep the 20 used keys; store their offsets as point attributes; Decimate (Collapse); rebuild the keys from the carried offsets. Rejected: binding by nearest surface (lip vertices followed the wrong lip) and protecting the mouth with a weighted vertex group (it collapsed the rest of the head).
- Known limit: the inside of the open mouth shows a few jagged triangles at close range (texture streaks with the unshaded material; the original bake already streaks there).

## Decisions

- 2026-12-17 (user): 20 k triangles; save the result and do the Godot export too.
- 2026-12-17 (Claude, proposed; user did not object): this is Task 9; clean-up becomes Task 10, documentation Task 11.

## Steps

- [x] Scripts in the project: `Blender/tools/decimate_guardian.py` (builds the low-poly .blend from `guardian.blend`), `Blender/tools/export_guardian_glb.py` (.glb with shape keys, one animation per NLA track).
- [x] `Blender/guardian_lowpoly.blend`: 20,000 triangles, 10,047 vertices, 20 shape keys, NLA `win`/`lose`. `guardian.blend` unchanged.
- [x] `app/glb/guardian/nimGuardian.glb` replaced: 92 MB → 6 MB.
- [x] `app/scenes/guardian.tscn` rebuilt (headless Godot script): new head mesh (same bounds as the old one, so same placement); animations taken from the new .glb (20 blend-shape tracks; old ones had 51 + rotation) with the user's mapping `playerWin` ← "lose", `playerLose` ← "win"; the head-rotation track copied from the old animations (the .glb export did not carry it); helmet, neck dress, materials, transforms unchanged; UIDs restored by hand after the save. 116 MB → 8.3 MB.
- [x] Headless checks: win → doors → final scene → reset; B22 timing unchanged (`playerWin` at +2.51 s); no errors.
- [x] A11 (debug APK, Compatibility): APK 244 → 93 MB; cold start 8.3 → 5.5 s (3 runs: 5.5 / 5.6 / 5.4 s); 60 fps in the main view. Not measured: fps during the Guardian close-up.
- [x] User check 1 (2026-12-17): expressions wrong — smile without the mouth opening, loss sequence (surprise → anger) gone; Guardian not back to neutral on reset.
  - Cause (Claude's bugs in the first version of the tools): `decimate_guardian.py` did not copy the shape keys' static values (`mouthSmileLeft` stayed at 1.0) and created the object NLA strips 1–2 frames long; the glTF export in NLA-track mode then baked most shape-key tracks to one constant key at 0 s. The reset was a symptom: `stop()` rewinds to frame 0, and frame 0 *was* the expression.
  - Fix: animations in `guardian.tscn` taken from the previous `guardian.tscn` (the user's own export), minus the 31 tracks of removed shape keys (all ≤ 0.01). Tools fixed: static values and strip timing copied; export in ACTIONS mode with the NLA muted during export. The new `.glb` now matches those animations exactly (max difference 0.0 sampled every 0.1 s, 21/21 tracks incl. the head rotation).
  - Headless checks again: expressions as before (e.g. `jawOpen` 0.25 at 1.0 s in both), reset after and during an animation returns face and head tilt to neutral, win sequence and B22 timing unchanged.
- [x] User check 2: expressions and reset in the editor (2026-12-17: "looks perfect").
- [x] Commit and push (`289ec40`, `11a895c`, pushed 2026-12-17).

## Result

- Guardian head 143,820 → 20,000 triangles, 51 → 20 shape keys, expressions and head tilt unchanged (user check).
- `guardian.tscn` 116 → 8.3 MB, `nimGuardian.glb` 92 → 6 MB; A11 debug APK 244 → 93 MB, cold start 8.3 → 5.5 s, 60 fps in the main view.
- Reproducible: `Blender/tools/decimate_guardian.py` + `export_guardian_glb.py` (Blender 5.3). Not measured: fps during the Guardian close-up on the A11.

---

# Task 10: Clean-up after the redesign — Completed [x] (2026-12-17, v0.1.1)

## Origin

- Review of 2026-12-17: files no scene uses (all exported, `export_filter="all_resources"`), dead code in `main.gd`, perf probe written for the old scene.

## Decisions (user, 2026-12-17)

- Unused files: delete them (option a; they stay in Git history). `glb/guardian/nimGuardian.glb` stays (target of `Blender/tools/export_guardian_glb.py`).
- Dead code in `main.gd`: remove.
- Perf probe: update to the new layout (option a).
- `app_start.txt` (user's Output log from Task 3): delete.

## Steps

- [x] Delete unused files (checked again: no `res://` path or UID reference in scenes, scripts, resources or `project.godot`): `glb/temple.glb`, `templeDoor.glb`, `stairs.glb`, `vase.glb`, `floor.glb`, `guardian/helmet.glb`, `guardian/neckdress.glb`, `textures/environment/*.exr` (4), `videos/finalScene.ogv`, `shaders/texture_UV_transform.gdshader`, `images/sourceLight.png` (with their `.import`/`.uid`); `app_start.txt`. Also 11 orphan `.import` files tracked in Git whose sources were deleted earlier (`glb/pilono*.glb.import`, `glb/helmet*.glb.import`, `glb/neckdress*.glb.import`): same intent as the decision. 39 files removed.
- [x] `main.gd`: remove `_resolve_vase_node()`, `_selected_symbol`, `locked_out`, old commented `_symbolSelected` versions and emission lines, `ANIMATION NAME` print.
- [x] Perf probe updated to the new scene: `temple` instead of `pilonoTemple`, no `floor`, no light/shadow configurations; new configuration "Guardian close-up, animation playing" (camera at `cameraGuardian`, `playerLose` restarted when it ends).
- [x] Headless checks (win, reset, B22, Guardian reset, probe): no errors. A11: APK 93 → 78 MB; cold start 5.5 / 5.5 / 5.3 s; probe: every configuration at the 60 fps cap (full scene 58.6, Guardian close-up with animation 59.8 fps, worst frame 40 ms). Game build reinstalled on the phone after the probe.
- [x] Commit and push (`e303b05`, pushed 2026-12-17).
- [x] User: open the editor once and play a game (2026-12-17: done, no errors).

## Result

- 39 unused or orphan files removed; dead code removed from `main.gd`; perf probe updated (adds the Guardian close-up).
- A11: APK 78 MB, cold start ≈ 5.4 s, 60 fps in every probe configuration.

---

# Task 11: Documentation update after the redesign — Completed [x] (2026-12-17, v0.1.1)

## Origin

- Tasks 2–10 changed the project (renderer, scene management, low-poly art without lights, shader fire, Guardian tools, clean-up); `docs/`, `appStatus.md`, `CLAUDE.md` and the playbook still describe the state of 2026-12-05/08.

## Decisions (user, 2026-12-17)

- Scope as proposed: `docs/en` + `docs/es` 01–05 and README, `06_art_budget.md` with measured results, dated `appStatus.md` entry, `CLAUDE.md` (D3–D9, remove the XState line), playbook lessons.
- Spanish documents: full mirror of the English ones (so `docs/es/06_art_budget.md` is added too).

## Steps

- [x] English docs 01–06 + README (2026-12-17): rewritten for the current state; new evidence label [Test] for headless runs, owner checks and phone measurements; document 05 keeps every D/B item with its status and adds B25–B29 (B25 black side bars, B26 oversized UI images, B27 win sequence stuck after the redesign — fixed in Task 8, B28 manual Guardian import, B29 stale LFS rules); document 06 gets a "Result (2026-12-17)" section.
- [x] Spanish mirror 01–06 + README (same sections and tables as the English files; `docs/es/06_art_budget.md` added).
- [x] `appStatus.md`: entry 17/12/2026 appended (changes since 08/12, corrections D3–D7 to the 05/12 entry, open items; nothing deleted). `CLAUDE.md`: rows counted from the camera (D1); XState line removed (D9). `GODOT_ANDROID_PLAYBOOK.md`: §11 lessons of 2026-12-17.
- [x] Commit (`1a5ebee`) and push (2026-12-17, at the user's request: "upload the documentation to GitHub").

## Result

- `docs/en` + `docs/es` (full mirror, 01–06 + README) describe the state after Tasks 2–10; `appStatus.md` entry 17/12/2026; `CLAUDE.md` D1/D9; playbook §11. Pushed to GitHub.

---

# Task 12: Reset during the end-of-game sequence (Task C: B5, B7) — Completed [x] (2026-12-17, v0.1.1)

## Origin

- B5 (document 05): a reset during the end-of-game sequence does not cancel it; running tweens and their callbacks continue.
- B7: Guardian not back to neutral on reset — fixed meanwhile (`AnimationPlayer.stop()` in `_reset()`, verified in Task 9); only the B5 case remains.
- User decision 2026-12-08 (Task 6 test): after a win, the UI stays disabled until the final scene.
- User 2026-12-17: proceed with Task C.

## Analysis (2026-12-17, code read; not run)

- `_end_game()` re-enables input at once (`main.gd` line 216). From then on, reset works during the whole end sequence.
- Win: reset during the camera tween → `playerWin` still plays when the tween ends → `_tweendoors()` → doors open, fade, final scene, although the board was reset. Reset during `playerWin` → `stop()` emits no `animation_finished`, so the doors do not follow; but reset during `_tweendoors` (≈ 7 s) lets the doors open and the final scene come anyway.
- Loss: reset during the 1 s camera tween to the Guardian → two camera tweens run at once (to the Guardian and back to the start), and `playerLose` starts after the reset. Reset during `playerLose` works (face back to neutral).
- The loss path also re-enables input in `_symbolsEmittingOff()`, called right after `_end_game("playerLose")`.
- Input is disabled with `get_tree().get_root().set_disable_input()`; the root viewport survives scene changes, so the final scene must enable it again.
- Android Back is a notification, not an input event: quit still works while input is disabled.

## Decisions

- 2026-12-08 (user): win → UI disabled until the final scene (quit button included; Android Back still leaves).
- 2026-12-17 (user): loss → UI disabled from the solver's last move until `playerLose` ends (option "lock until the animation ends"; rejected: lock only the camera move; reset cancels everything).

## Steps

- [x] Decide the loss path (user, 2026-12-17: lock until `playerLose` ends).
- [x] `main.gd`: `_end_game()` no longer enables input. `sceneManager.gd`: new `_change_to()` enables input before every scene change (the flag lives on the root viewport, which outlives the scenes).
- [x] Loss path: `_symbolsEmittingOff(symbolsOff, end)` enables input only when the game goes on; `_guardianAnimationFinished()` enables it when `playerLose` ends.
- [x] Headless checks (throwaway `lock_test.gd`): win → input disabled at +0.04 s, `playerWin` +2.50 s, enabled at +13.03 s together with the final scene; loss → disabled at +0.04 s, `playerLose` +3.60 s, enabled at +7.11 s when it ends. Regression: reset from the final scene, B22 timing, Guardian reset after/during an animation — unchanged, no errors.
- [x] User check in the editor (2026-12-17): "UI buttons disabled during animations: correct". Re-enabling after `playerLose` and in the final scene: checked headless only.
- [x] Docs updated (EN/ES 02, 03, 05: B5 fixed, line numbers; `appStatus.md` addendum). Commit and push (`7758868` + this commit, pushed 2026-12-17).

## Result

- B5 fixed: no reset can overlap the end-of-game sequence (win: locked until the final scene; loss: locked until `playerLose` ends). B7 already fixed by the reset to frame 0 (Task 9).
- Tween references and a "game counter" were not needed: the input lock removes the overlap.

---

# Task 13: UI task (B15, B25, B26, D8) — Completed [x] (2026-12-17, v0.1.1)

## Origin

- Document 05, recommendation 1; user chose it 2026-12-17 ("Option 1").
- B25: black bars at the sides on wide phones (A11 is 19.5:9; game is 16:9 with stretch aspect `keep`).
- B26: 12 UI images of 2048 × 2048, 29.7 MB, imported lossless, drawn at 75–192 px.
- B15: final scene — fade rectangle and video placed with offsets from an old layout; reset button not centred.
- D8: `settingButton` does nothing and sits at x = 2260, outside the 1280-px canvas (never visible).

## Analysis (2026-12-17, headless screenshots at 1280×720 and 1560×720)

- `project.godot`: only `stretch/mode="viewport"`; aspect is the default `keep` → bars on wide screens.
- With aspect `expand` at 19.5:9: the 3D view widens, but grey strips appear at both sides of the main scene (the scenery does not reach that far); the UI stays at its 16:9 positions (buttons left of centre), because the UI nodes use fixed offsets, not anchors. Final scene: the video keeps its 16:9 size, so a grey band fills the right side.
- Images: every button image has ≈ 66 px of empty margin per side at 2048 px; import is lossless (`compress/mode=0`), no size limit, no mipmaps.

## Decisions

- 2026-12-17 (user), B25: fill the screen — stretch aspect `expand`, UI anchored, scenery widened so no grey strips, final-scene video covers the screen (rejected: coloured bars; keep as is).
- 2026-12-17 (user), B26: import limit 256 px; source PNGs untouched (rejected: resize the sources; leave as is).
- 2026-12-17 (user), D8: `settingButton` stays, hidden and out of view; its function comes later (rejected: remove; show inactive).

## Steps

- [x] Decide: wide screens (B25), image size (B26), `settingButton` (D8).
- [x] Implement: `project.godot` stretch aspect `expand`; `main.tscn` mountain 1.35× wider (28 → 37.8); `UI.tscn` root full-screen with `mouse_filter = ignore`, button row anchored bottom-centre, result label centred, `settingButton` `visible = false` (still at x = 2260); `UI_finalScene.tscn` reset button anchored bottom-centre; `finalScene.tscn` root without the old offsets, video inside an `AspectRatioContainer` (16:9, cover), fade rectangle full-screen (B15); `finalScene.gd` new video path; 12 image imports `size_limit = 256`.
- [x] Checks (2026-12-17): headless screenshots at 1280, 1560 and 1600 × 720 — button row centred at every width, quit at (50, 50), no grey strips at the start, Guardian and entry camera positions; real mouse click on a vase still selects it; final-scene video covers the screen (1600 × 900 at 20:9, crops 90 px top and bottom); win sequence → final scene unchanged. A11: APK 57.0 MB (Task 10 build: 78.1 MB), full screen without bars, no Godot errors in logcat.
- [x] User check in the editor and on the A11 (2026-12-17): "Everything is working correctly"; adjustments asked: wider button spacing, slightly larger vases; temple texture later (user, no app change).
- [x] Adjustments (user decisions 2026-12-17): button separation 4 → 20 px (row 233 → 265 px, still centred); vase scale 0.8 → 0.9 in `vase.tscn` (positions in `main.gd` unchanged; no overlaps in the headless screenshot; real click still selects). New build installed on the A11.
- [x] User check of the adjustments (2026-12-17, editor and A11); the owner raised the vessel heights in `main.gd` by 0.12 (rows at y 3.85, 2.87, 1.88, 0.85).
- [x] Docs (EN/ES 01, 02, 03, 04, 05, 06, README; `appStatus.md` addendum), commit and push.

## Result

- B25 fixed: full screen on wide phones (aspect `expand`, anchored UI, wider backdrop, video cover). B15 fixed: final-scene layout. B26 fixed: images imported at 256 px, debug APK 78 → 57 MB. D8: `settingButton` hidden until settings exist.
- Owner adjustments: button gap 20 px, vessel scale 0.9 with corrected heights.
- Not measured in this task: frame rate and cold start on the A11 (no 3D change except the backdrop scale and vessel size).

---

# Task 14: Code clean-up and project tests (B12, B13, B14, B18; document 05 §5.3.1) — Completed [x] (2026-12-17, v0.1.1)

## Origin

- User chose it 2026-12-17 ("Option 2") after Task 13.
- Document 05: B12 (`_play()` random branch would loop forever on an empty board; unreachable today), B13 (`!isymbol == ind` at `main.gd` line 162 relies on precedence), B14 (`timerSymbolsOff` connected with `bind` and disconnected every turn), B18 (unused variables, debug `print`s, old commented shader code).
- Document 05 §5.3.1 and playbook §8: turn the throwaway headless checks of Tasks 8–13 into project tests in `app/tests/`, run before every release.

## Analysis (2026-12-17, code read)

- Unused in `main.gd`: `moveLabel`, `randomButtonActive`, `light` (declared, never used); `nRows`; commented-out lines in `_play()`. Seven `print`s in `_symbolsPlayerDelete`, `_play`, `_reset`.
- The solver lives inside `_play()` and works on the scene (vessel nodes), so it can be tested through the scene: set a board, call `_play()`, check that an unsafe board becomes safe (nim-sum 0) and a safe board loses at least one vessel in one row.
- Throwaway checks available to turn into tests: win sequence and input lock (`lock_test`), loss lock, reset from the final scene (`reset_test`), B22 timing (`b22_test`), Guardian face reset after/during an animation (`reset_face_*`), UI layout at several widths and real click (`check.gd`).
- The debug export preset already excludes `tests/*`; the perf-probe preset needs `tests/perf_probe` and stays as it is.

## Decisions

- 2026-12-17 (user): scope = small fixes + tests, no board refactor (B11 stays as it is; rejected: refactor the board into a class; tests only).
- 2026-12-17 (user): plain headless GDScript tests + one runner, exit code 1 on failure (rejected: GUT add-on).
- 2026-12-17 (user): remove the debug `print`s (rejected: debug builds only; keep).

## Steps

- [x] Decide scope, test form, debug output.
- [x] Small fixes: B12 `_on_timer_play_timeout()` plays only while a row is not empty (the old guard counted vessel nodes, always > 0); B13 `isymbol != ind`; B14 `timerSymbolsOff` connected with `CONNECT_ONE_SHOT`, the manual `disconnect` removed; B18 unused `nRows`, `moveLabel`, `randomButtonActive`, `light` and the handler `_randomButton` (it only toggled `randomButtonActive`; reset reads the button state) removed, all 7 `print`s and the commented-out code in `_play()` removed, old commented-out fragment block (46 lines) and commented-out code lines removed from `quadMeshShader.gdshader`.
- [x] Tests: `app/tests/run_tests.gd` (runner), `app/tests/game_test.gd` (helpers), `app/tests/game/test_solver.gd` (default board safe; 25 unsafe boards become safe; 15 safe boards get one legal move; empty board gives no move — B12), `test_end_sequence.gd` (win: input locked until the final scene, Guardian after the last fire — B5, B22; loss: locked until `playerLose` ends), `test_reset.gd` (from the final scene; doors close; Guardian face neutral — B7), `test_ui.gd` (layout at 1280/1560/1600 × 720, a real tap selects a vessel, final video covers the screen). Command: `<godot> --headless --path app -s res://tests/run_tests.gd [-- filter]`.
- [x] Run (2026-12-17): 12 passed, 0 failed, 41 s, no engine errors. Mutation check: four deliberate breakages (input unlocked in `_end_game`; no wait for the last fire; solver row-index bug; UI root catching taps) each made the matching test fail; files restored.
- [x] User check in the editor (2026-12-17): "everything is correct".
- [x] Docs (EN/ES 01–05, README: B12, B13, B14, B18 fixed, new line numbers, tests and how to run them), playbook §11 lesson, `appStatus.md` addendum; commit and push.

## Result

- B12, B13, B14, B18 fixed; `main.gd` 362 → 336 lines; no debug output.
- 12 project tests in `app/tests/` with one runner (≈ 41 s, exit code 1 on failure); each proven able to fail.
- B11 (board kept three times) left as it is by decision.
- Side effect to decide later: cold-start timing used Godot's "reset" print as its end marker; that print is gone, so the next measurement needs another marker.

---

# Task 15: Fire look — faster fade with a random mask, conical flame — Completed [x] (2026-12-17, v0.1.1)

## Origin

- User, Task 6 (2026-12-08): the fade-out is "too vertical and a bit slow"; idea: faster fade plus a second, random mask, so random parts of the flame disappear while the bottom-to-top fade goes on.
- User, 2026-12-17: chose this task; also wants the flame slightly wider at the base than at the top ("conical"); today it looks completely vertical.

## Analysis (2026-12-17, code read)

- `quadMeshShader.gdshader`: the flame's width comes from `mask_texture`, a `CurveTexture` (0 at x = 0.23, 1 at x = 0.50, 0 at x = 0.78) sampled only across the quad, so the outline is the same at every height → vertical look.
- Fade: `vase.gd` moves `dissolve_amount` 0 → 1 in `dissolve_duration` = 1.5 s; the shader cuts from the base upwards. `dissolve_softness` is 0 in `vase.tscn`, so the cut is a sharp line and its noise term has no effect.
- Each vessel has its own material (`resource_local_to_scene`), so per-vessel random values are possible.
- `noise_texture` values lie between ≈ 0.46 and 1 (colour ramp), which a random mask has to normalise.

## Decisions

- 2026-12-17 (user): cone 1.3 at the base / 0.6 at the top (rejected: 1.5 / 0.45; vertical).
- 2026-12-17 (user): fade style F — random 0.5, softness 0.3, noise scale 1.5 (rejected: G fine patches, H medium, C hard holes).
- 2026-12-17 (user): fade time 1.5 → 1.0 s (rejected: 0.75 s, 1.2 s).

## Steps

- [x] Shader: uniforms `cone_base_width`, `cone_top_width` (outline narrows from base to top), `fade_random`, `fade_noise_scale`, `fade_seed` (static noise pattern per vessel, set by `vase.gd`); the dissolve threshold now runs from −softness to 1 so the flame is whole at 0 with any softness.
- [x] Comparison images (headless renders, 5 option sets × 5 fade steps); user chose.
- [x] Applied in `vase.tscn` (material) and `vase.gd` (`dissolve_duration` 1.0); 12 project tests pass; build installed on the A11.
- [x] User check (2026-12-17): "It looks great"; no parameter changes.
- [x] Found by the user on the A11 (2026-12-17): after Exit (or Back) the app reopened at the last frame of `playerLose`, because Exit only moves the app to the background (`moveTaskToBack`, decision 2026-12-08, to avoid the quit crash). User decision 2026-12-17: reopening after Exit/Back always starts a fresh game (rejected: fresh only after a game end; keep). `SceneManager.quit_app()` now calls `go_to_main()` after `moveTaskToBack(true)`; Home still resumes. Build installed on the A11.
- [x] User check on the A11 (2026-12-17): Exit/Back after a loss, mid-game and from the final scene → reopening starts a fresh game: correct.
- [x] Docs (EN/ES 02, 03, 04, 05), `appStatus.md` addendum; commit and push.

## Result

- Conical flame (1.3 / 0.6); fade-out 1.0 s with soft random patches per vessel (F); values chosen from comparison renders.
- Reopening after Exit or Back always starts a fresh game (Android); Home still resumes.
- Tests: 12 pass. Not measured: frame rate on the A11 with the new shader (two extra texture reads per fire pixel; the user saw no problem).

---

# Task 16: Visual redesign — temple carved into the mountain — Completed [x] (2026-12-19, v0.1.1, commit `e765501`, build `nimortal-task16c.apk`)

## Origin

- User, 2026-12-17: not satisfied with the overall look; target image `appVisualTarget.png` (warm sandstone, low sun with strong shadows, eroded cliff with volume, temple carved into the cliff, sandy ground).
- Constraints (user): vessels and stairs keep their positions and sizes (textures may change); the Guardian stays on the temple lintel (or close); game logic unaffected; meshes and textures as light as possible. A wide render may serve as a help or promotional image.
- Claude's limits, agreed: procedural modelling, materials and baked lighting via headless Blender scripts; no hand sculpting or painting; detailed relief figures would need a texture supplied by the user.

## Decisions

- 2026-12-17 (user): define the task and start with a proof of concept, in a new file; `Nimortal.blend` stays untouched.

## Steps

- [x] Read `Nimortal.blend` (2026-12-17). It is not the layout source (temple and Guardian sit elsewhere there); layout taken from the game (`main.tscn`, world bounds measured in Godot).
- [x] Proof of concept, first pass (2026-12-17): `Blender/tools/build_carved_poc.py` builds `Blender/NimortalCarved.blend` from scratch: cliff with volume and an alcove, carved façade (pylons, gate block, cornice, door, channels, square holes), sand ground, warm low sun; stairs, vessels and Guardian appended from `Nimortal.blend` at their game positions (preview materials only). `Nimortal.blend` untouched.
- [x] User feedback (2026-12-17): direction accepted; the user moved the Guardian above the lintel and lowered the Cycles samples in `NimortalCarved.blend` by hand; next round, cliff first.
- [x] Cliff, second pass (2026-12-17): vertical buttresses, fluting and erosion gullies; script mode `--cliff-only` replaces only the cliff in the existing file, keeping the user's edits (backup of the file taken first).
- [x] Cliff material (2026-12-17, user asked): crack cells removed; two-tone colour variation, vertical stains, fine grain plus mid-scale roughness, dark crevices from ambient occlusion (to be baked). Also used by the ledge; applied with `--cliff-only`.
- [x] Temple, second pass (2026-12-17, user asked): raised gate frame; stepped gate cornice (top kept at the old lintel height); cornice bands on the pylon tops; new material (low-contrast sandstone, faint ashlar joints, worn edges, darker corners); facade UVs for the inscriptions the user will add later (`templeSymbol.png`, `templeInscriptions.png`). Script mode `--temple-only` keeps the user's edits.
- [x] User added the temple symbol by hand (2026-12-17): UV map `UVMap_templeSymbol` on `temple_facade`; `templeSymbol.png` (Image Texture, Repeat) drives a Mix factor in the temple material (orange colour). Reviewed by Claude (close-up render).
- [!] Found 2026-12-17: the user's save (20:09) replaced the temple pass of `0da8487`. The file has the old temple (no `gate_frame`, `gate_cornice`, `pylon_cornices`; old material `sandstone_temple`) and only one UV map (`UVMap_templeSymbol`). The script still has the temple pass.
- [x] Decision (user, 2026-12-18): option A — `--temple-only` rebuilds the symbol too.
- [x] Decision (user, 2026-12-18): symbol fixes accepted. Found while reading the file (save of 2026-12-18 15:23): `templeSymbol.png` has no transparency (white symbol on black, alpha 1), so Color stays the factor (the "Alpha" fix does not apply); Extension Clip and the carved bump were already in the user's material. Applied by the script: pigment factor 0.5, separate bake UV map.
- [x] Decision (user, 2026-12-18): working rule — Blender closed (or File > Revert) before Claude runs a script on `NimortalCarved.blend`; the user says when a save must be kept. Claude backs up the file before each run.
- [x] Decision (user, 2026-12-18): the ground is not seen while playing; it will appear only in rendered images (help section, presentation). No ground mesh in `main.tscn`, so it needs no baking, reduction or export.
- [x] (2026-12-18) Symbol rebuilt by `--temple-only` and run on the file (backup first; Blender closed). Temple pass back: `gate_frame`, `gate_cornice`, `pylon_cornices`, material `sandstone_temple_v2` with the symbol (pigment 0.5, carved bump). Two preview renders checked by Claude; to be judged by the user. Details: back wall of the pylon gap (x 6.14, y ±1.45, z 6.82–9.6), planar UV map `UVMap_templeSymbol` copied from the user's file (0.2993 UV/m, origin y −1.45, z 6.82 → UV 0.0624, −0.0379); bake UV map `UVMap` (smart project) kept separate.
- [x] (2026-12-18) User: symbol position fine; `NimortalCarved.blend` committed (`085a6a2`); ground next.
- [x] (2026-12-18) Ground, first pass (render-only): script mode `--ground-only`; ground 120×120 grid with small lumps (28.8k tris), material `sand_v2` (pale dust over warmer base, dark grit, wind ripples as bump); 293 stones (6 shapes, denser near the cliff foot and the stairs); 72 dry shrubs (4 shapes, twigs). Nothing under the stairs. Checked by Claude on two extra camera views (not saved in the file); to be judged by the user.
- [x] (2026-12-18) User: ground "looks great", kept as is. Decision (user): a camera for future renders, for now the same front view as the game camera; the help content is not decided yet. Idea for later (user): an automatic introduction on the first launch only (not on reset), also telling the legend of the Nim civilization and the fountain of eternal life.
- [x] (2026-12-18) Camera `CameraRender` saved in the file (game camera of `main.tscn`: Godot (71, 14, 0), pitch -10°, vertical fov 12°; 1920×1080; active camera, so F12 renders it; kept if moved by hand). Cliff: warmer sunlit tone, fine weathered lumps in the bump. Temple: fainter ashlar joints (mortar 0.84, bump 0.2). Previews checked by Claude; to be judged by the user.
- [x] Decision (user, 2026-12-18): keep the cliff and temple tweaks.
- [x] Decisions (user, 2026-12-18) for bake and reduction (plan reviewed in chat):
  1. Cliff: A, one camera-facing card: what the game camera sees, projected onto a slightly bent low-poly sheet (≈ 0.5–2 k tris), one texture.
  2. Temple: A, keep the low-poly mesh with its bake UV map; bake colour with lighting into one texture.
  3. Ledge and stair sides: baked into the cliff texture.
  4. Lighting: as now: everything baked into the colour (sun, sky, AO, bump); unshaded materials in Godot.
  5. Assets: replace `mountainMaterial.png` and `templeMaterial.png` in place (paths, UIDs and scenes kept).
- [!] Found 2026-12-18: Cycles is no faster on the GTX 1080 than on the CPU here (OptiX: "installed NVIDIA driver is too old"; CUDA small test GPU 2.17 s vs CPU 2.07 s). With CPU + OptiX + CUDA all enabled, a 2400×1000 render did not finish in 20 min. The saved file renders with EEVEE (the user's choice). Bake script: CUDA only, 16 samples by default. Possible user action: update the NVIDIA driver.
- [x] Bake step 1 (2026-12-18): `Blender/tools/bake_carved.py` (reads `NimortalCarved.blend`, never saves it). Cliff card 3,584 tris, texture rendered from the game camera (wider and taller frame: 2.4:1, fov 15°), 1024²; temple 487 tris (hidden faces removed, door tunnel to x 4.5), Combined bake 2048² → 1024². Masters in `Blender/textures/baked/`, meshes in `app/meshes/carved/` (OBJ). Run time ≈ 11 min (16 samples). Not yet in the game scenes.
- [!] 2026-12-18: the bake overwrote `app/textures/templeMaterial.png`, which held the user's uncommitted change (last commit of that file: 2026-12-17). No backup was taken by Claude; the committed version is in Git. Reported to the user.
- [x] User (2026-12-18): the old temple texture is not an issue (can be regenerated). The user will try updating the NVIDIA driver.
- [→] Temple texture: many black islands (faces in full shadow or against the cliff) waste space; moved to the "later" list below (remove more hidden faces, pack by visible area).
- [x] Render/bake speed (user asked 2026-12-18): samples are low (bake 16, PoC previews 48; denoiser on), so samples are not the cause. Probable causes, not measured: Cycles gains nothing from the GPU here (driver), and the materials use Ambient Occlusion nodes (cliff, temple) and Pointiness, which trace extra rays per sample; 57 k-tri cliff and ≈ 400 objects. Next session: after the driver update, re-time a small render with OptiX; if still slow, test without the AO nodes (bake AO once, or lower its samples).
  - Result 2026-12-19 (after driver update): CameraRender 960×540, 48 samples: CUDA 5.3 s, OptiX 7.4 s (171 s first run, kernel build), CPU 106 s. **Decision (user, 2026-12-19): keep CUDA** (only CUDA devices enabled in `bake_carved.py` and `build_carved_poc.py`). AO-node test not needed. Bake time to be re-measured at the next bake.
- [x] Bake step 2 (2026-12-19): outline matches from all four cameras; dark wedges beside the top stair in the entry view (user to decide); cliff softer in close-ups. Was: silhouette check of the card against the 57 k cliff from the game camera and from the win-sequence cameras (Guardian, entry).
- [x] Bake step 3 (2026-12-19): OBJ used directly (no `.glb`); OBJ now exported triangulated (Godot fanned the concave facade n-gon over the door). Decision (user, 2026-12-19): dark wedges in the entry view accepted for now.
- [x] Bake step 4 (2026-12-19): `mountain` node and temple mesh replaced; doors, entry light, Guardian checked on Godot screenshots by Claude; 12 tests pass. User checked in the editor (2026-12-19): Guardian lowered 7 cm to touch the lintel (decision A); stairs texture tinted sandstone (decision A, variant 1). RESUME HERE: bake step 5.
- [x] Bake step 5 (2026-12-19): tests (13), A11 export, perf probe, cold start, APK size — results in Result below. A11 checks by the user led to:
  - Decision (user, 2026-12-19): 3D at 75 % (`rendering/scaling_3d/scale`; 85 % was also seen).
  - Decision (user, 2026-12-19): camera zoom 1.2 (FOV 12° → 10.01°, pitch 10° → 9.48°), Guardian fully visible; the three action buttons in a column on the right, exit in the top-right corner (two test layouts compared on the A11).
  - Decision (user, 2026-12-19): exit and reset lit when usable, dark whenever taps are ignored (`main.gd` `_set_input_locked`, `UI.gd` darkens while held); new test `test_exit_reset_follow_input_lock`.
  - Decision (user, 2026-12-19): cliff card re-baked at 2048² (saw-toothed edges at 1024², shown to come from the texture, not the 3D resolution); `bake_carved.py --cliff-only`.
  - Guardian lowered a further 17 cm (7.61): bust on the lintel (the baked shadow ellipse stays on the lintel top).
  - Decision (user, 2026-12-19): fire edge option A ("mute" the edge), version 2 of 3 (`edge_brightness` 1.0, `edge_fade` 0.5); approved on the A11.
- [x] Bake step 6 (2026-12-19): docs EN/ES (README, 02, 03, 04, 06), `appStatus.md`, commit, push.
- [x] Renders judged by the user (2026-12-18/19, several rounds; see above).
- [x] (After approval) export to Godot, node paths used by `main.gd` kept, perf probe on the A11, tests (bake steps 3–5).

## Result

- The game now shows the temple carved into a sandstone cliff (owner's target `appVisualTarget.png`). Built procedurally in `Blender/NimortalCarved.blend` (`build_carved_poc.py`), baked by `bake_carved.py` (CUDA): cliff = one camera-facing card (3,584 tris, 2048² texture rendered from the game camera), temple = 487 tris with lighting baked (1024²), stairs tinted sandstone. Render-only ground and `CameraRender` for future help and store images.
- Play view: camera zoom 1.2, buttons in a right-hand column, exit top-right; exit and reset lit only when a tap works. Guardian rests on the lintel. Softer fire edge.
- A11 (Galaxy A11, 2026-12-19): full scene 47.3 fps with the 3D at 75 % (37.1 at 100 %), Guardian close-up 60; cold start ≈ 5.1 s; debug APK 58.4 MB. Accepted by the owner on the phone. Not traced: the scene was already at ≈ 45 fps before the carved scene (58.6 in Task 10).
- Tests: 13 pass (new: exit/reset follow the input lock; layout test rewritten for the right-hand column). Docs EN/ES updated.

## Set aside for later (2026-12-19)

- ~~Temple doors: a more suitable texture~~ → done in Task 17 (2026-12-19).
- ~~Guardian: review its texture (user, 2026-12-19)~~ → done in Task 23 (2026-12-24).
- Dark wedges beside the top stair in the entry view (accepted for now, 2026-12-19).
- Temple texture packing: black islands waste space (remove more hidden faces, pack by visible area).
- Stair textures and side-wall inscriptions or figures: the user experiments on copies of `NimortalCarved.blend` (the current file has no wall symbol since Task 17) and names the file to discuss and bake from (user, 2026-12-19).
- First-launch introduction (legend of the Nim civilization, fountain of eternal life; user, 2026-12-18).
- Settings screen (D8): left-handed mirror of the button column could live there; hidden `settingButton` has a stale offset.
- Frame-rate drop between Task 10 (58.6 fps) and the pre-carved baseline (45.4 fps): not traced.
- Watch item (Task 17, 2026-12-19): Guardian head missing once on the A11, not reproduced; note the steps if it happens again.

---

# Task 17: Temple doors texture — Completed [x] (2026-12-19, v0.1.1, build `nimortal-task17b.apk`)

## Origin

- User, 2026-12-19 (Task 16 "Set aside for later"): a more suitable texture for the temple doors.

## Analysis (2026-12-19, code read + Godot screenshots)

- `templeDoor.tscn`: one box, 12 triangles, local 0.59 wide × 2.06 high × 0.47 deep (× 1.3 temple scale); unshaded flat light grey (0.89, 0.87, 0.88), no texture. The box keeps Blender's default cube UVs (front face gets only one square of a cross layout).
- Two instances `templeDL` / `templeDR` in `temple.tscn`; `main.gd` `_tweendoors` slides them apart 0.3 along Z (sliding doors, not hinged) once the camera reaches the entry; reset slides them back.
- On screen: small in the play view; in the entry view about 155 × 325 px for the pair on the A11 (1560 px wide). A 256–512² texture is enough.
- `NimortalCarved.blend` already has `doorL_preview` / `doorR_preview` (flat dark wood, preview only) at the game door place, so the door can be modelled and baked with the same sun as the temple.
- Behind the doors: black entry and the white strip of light ("source of eternal life"); today the light-grey doors almost match that strip.

## Decisions

- 2026-12-19 (user): dark bronze doors (style A), baked in Blender (method 1); renders first.

## Steps

- [x] Style and method chosen by the user (2026-12-19).
- [x] Preview renders (2026-12-19): relief modelled on the game door boxes (Blender coords: front x 7.09, back 6.33, z 2.892–5.563; L y −0.577…−0.032, R −0.032…0.641; 4 mm seam), Cycles CUDA 48 samples, scratch copy of `NimortalCarved.blend` (never saved; the user had Blender open). Three variants: v1 panels, rails, studs and two bosses; v2 same frame, temple symbol in gilt relief across both leaves (1.0 m wide, centred z 4.25; it splits at the seam); v3 v2 with dull symbol and verdigris patina. First round too light (read as wood): base darkened to (0.13, 0.075, 0.035). Views: entry camera, game camera, door close-up.
- [x] User picked v2 (2026-12-19): gilt temple symbol across both leaves.
- [x] Bake (2026-12-19): `Blender/tools/bake_doors.py` (reads `NimortalCarved.blend`, never saves it; vessel placeholders hidden). Detailed doors baked "Combined", selected to active, onto one quad per leaf; texture `app/textures/templeDoorMaterial.png` 512 × 1024 (left leaf u 0–0.5, right 0.5–1; master 1024 × 2048 in `Blender/textures/baked/doors_master.png`); mesh `app/meshes/carved/temple_door.obj` (same 12-triangle box, front face → u 0–0.5, other faces → a point on the outer frame bar). First bake (256 samples, 18.6 min) had black squares where rails overlapped the stiles: rails now stop at the stiles; 128 samples (≈ 9 min).
- [x] Godot (2026-12-19): `templeDoor.tscn` uses the OBJ and the texture (unshaded); `temple.tscn` gives `templeDR` its own material with `uv1_offset` 0.5 (editable-children override). Screenshots checked by Claude: closed, half open and open (symbol splits with the doors), play view. 13 tests pass. Debug APK `build/nimortal-task17.apk` 58.7 MB (+0.3 MB).
- [x] A11: `nimortal-task17.apk` installed and running (2026-12-19).
- [x] User check on the A11 (2026-12-19): "the doors look great". Perf probe not run (one extra 512 × 1024 texture, same triangles).
- [x] Decision (user, 2026-12-19): remove the temple symbol from the wall above the Guardian (same symbol as the doors, redundant); option A: switch `SYMBOL_ON = False` in `build_carved_poc.py` (material and symbol UV map skipped; deleting the UV map by hand would have spread the image over the bake UVs, and `--temple-only` would bring it back), `NimortalCarved.blend` rebuilt with `--temple-only` (Blender closed; backup in the scratchpad), new `bake_carved.py --temple-only` (cliff card untouched).
- [x] Temple re-bake (2026-12-19): 49 s (Combined, 16 samples); `templeMaterial.png`, `temple_master.png`, `temple_carved.obj` (487 tris, new UV layout) replaced; cliff card unchanged (checksum). Godot screenshots (Guardian close-up, play view) checked by Claude: wall clean. 13 tests pass. `build/nimortal-task17b.apk` (58.7 MB) installed and running on the A11.
- [x] User check on the A11 (2026-12-19): wall "looks good".
- [!] 2026-12-19: once, the Guardian's head was missing on the A11 (helmet and neck dress shown; Claude's screenshot confirmed it). Not reproduced: same build fresh, Home/back, exit/reopen, screen off/on, a full lost game with the Guardian animation, reset; earlier builds fine; the two newest APKs differ only in the temple mesh. Decision (user, 2026-12-19): option A, watch item (note the steps if it happens again; Claude reads the phone log at once).
- [x] Docs EN/ES (README, 02, 04), `appStatus.md`, commit, push.

## Result

- Dark bronze doors with the temple symbol in gilt relief, split across both doors (it parts when they open). Baked in Blender (`bake_doors.py`) onto the same 12-triangle box; one 512 × 1024 texture; APK +0.3 MB.
- The symbol on the wall above the Guardian removed (`SYMBOL_ON = False`; temple re-baked with the new `bake_carved.py --temple-only`, 49 s).
- 13 tests pass. Checked by the user on the A11. Frame rate not re-measured (one small texture, same triangles).
- Watch item: Guardian head missing once on the A11 (see above).

---

# Task 18: Settings button with a placeholder screen — Completed [x] (2026-12-19, 0.1.1 in development)

## Origin

- User, 2026-12-19: add a Settings button (D8); content of the settings screen to be discussed later.

## Decisions

- 2026-12-19 (user): bottom-right corner, mirroring Exit (Claude's recommendation: away from Exit to avoid mistaps, balanced right edge, thumb reach).
- 2026-12-19 (user): tapping it opens a placeholder screen for now.
- Claude's choices (to confirm on the A11): reuse the hidden `settingButton` and its pictures (`settingPressed.png` lit when usable, `settingNormal.png` dark while taps are ignored, like Exit and Reset); placeholder = dimmed full screen with a centred panel ("Settings", "Coming soon") and a Close button; the panel blocks taps to the game while open.

## Steps

- [x] Button (2026-12-19): `settingButton` (was hidden, stale offset 2260) anchored bottom-right, 50 px from the right and bottom edges, 75 × 75; lit `settingPressed.png` when usable, dark `settingNormal.png` while disabled; `main.gd` `_set_input_locked` disables it with exit and reset; `UI.gd` darkens it while held (the final scene has no settings button; `UI.gd` skips it there).
- [x] Placeholder (2026-12-19): `settingsPanel` in `UI.tscn`: full-screen black at 60 % (takes every tap), centred box 460 × 300 with "Settings", "Coming soon" and a Close button; `UI.gd` opens and closes it. Not done: Android Back closes the app even while the screen is open (it quits as before).
- [x] Tests (2026-12-19): layout test checks the corner position and that no vessel is under it; lock test includes settings; new `test_settings_placeholder` (opens, blocks a tap on a lit vessel outside the box, closes, tap works again). 14 pass. Mutation checks: lock line removed → lock test fails; background made click-through → placeholder test fails (first version tapped a vessel under the box and could not fail; fixed). Screenshots checked by Claude. `build/nimortal-task18.apk` (58.7 MB) installed and running on the A11.
- [x] User check on the A11 (2026-12-19): position and look correct; darkens correctly; placeholder looks good and closes correctly.
- [x] Android Back (user, option A, 2026-12-19): Back first closes an open screen of the group `close_on_back` (`SceneManager.close_open_screen()`; `settingsPanel` is in it); with none open it leaves the app as before. New test `test_back_closes_settings` (mutation: group removed → fails). 15 tests pass. A11 (`nimortal-task18b.apk`), checked by Claude with adb: settings open → Back → screen closed, app still in front; Back again → app to background; reopened fine.
- [x] Docs EN/ES (README, 02, 04, 05: D8 updated), `appStatus.md`; commit, push.

## Result

Settings button in the bottom-right corner, following the input lock; placeholder screen that blocks the game and closes with Close or Android Back. 15 tests pass. Checked by the user on the A11 (button, darkening, placeholder, Close); Back behaviour checked by Claude on the A11 via adb, not by the user. Next: settings content (owner).

---

# Task 19: Settings window with tabs and language selection — Completed [x] (2026-12-19, 0.1.1 in development)

## Origin

- User, 2026-12-19: Settings should offer at least (1) language (English or Spanish, English the default), (2) music on/off and volume, special sounds on/off, (3) Help: paginated pages explaining how to play, like Join the Points!; maybe more information later.

## Decisions

- 2026-12-19 (user, 1A): three tasks — 19 = Settings window + language; 20 = Help pages; 21 = music and sounds (needs sound files).
- 2026-12-19 (user, 2A): tabs Settings | Help, as in Join the Points!.
- 2026-12-19 (user, 3): languages Device, English, Español; the Device option is kept for now and may be removed later.
- 2026-12-19 (user, confirmed): English is the default on first launch; Device follows the phone's language (English text when it is neither English nor Spanish). Language names shown in their own language.
- Claude's choices: gettext `locale/es.po` (as Join the Points!); choice saved in `user://settings.cfg` by a new autoload `Settings` (Task 21 will add the audio values there); Spanish text written by Claude, reviewed by the user; the Help tab shows "Coming soon" until Task 20.

## Steps

- [x] Autoload `Settings` (`scripts/settings.gd`, first in the autoload list): loads/saves `user://settings.cfg`, sets the locale at start and on change.
- [x] `locale/es.po`: Settings, Help, Language, Device, Close, Coming soon, YOU WIN/LOSE (→ GANASTE/PERDISTE). Also fixed: the hidden result label said "YOU LOST" in the scene and had a stray space before the line break in code.
- [x] Window: `TabContainer` Settings | Help (Help: "Coming soon"), language buttons built by `UI.gd` from `Settings.LANGUAGES` (names in their own language, only "Device" translated), Close; opens on the Settings tab.
- [x] Tests: new `test_settings.gd` (default English, choice saved and read back, device choice, Spanish text, buttons, tab titles); 17 pass. Mutations: no save → fails; no translation file → fails. Screenshots EN/ES checked. A11 (`nimortal-task19.apk`, phone language es-US): starts in English; Español translates the window; kept after a full restart (checked by Claude via adb).
- [x] User check on the A11 (2026-12-19): "Everything looks perfect" (window, Spanish text, English default).
- [x] Docs EN/ES (README, 01–05; new 02 §2.3 `Settings`), `appStatus.md`; commit, push.

## Result

Settings window with tabs Settings | Help; language Device / English / Español, English by default, kept in `user://settings.cfg`; Spanish texts in `locale/es.po`. 17 tests pass. Checked by the user on the A11.

## Next (user, 2026-12-19)

- Task 20, Help pages: the user prepares the help content (Claude builds the paginated pages from it, Back / Next and swipe as in Join the Points!, both languages).
- The user also works on the temple texture (side-wall inscriptions or figures, on a copy of `NimortalCarved.blend`).
- Task 21, music and sounds: sound sources to be chosen (ACE-Step, CC0 libraries or the user's files).

---

# Task 22: Temple facade — inscriptions and four fixed holes — Completed [x] (2026-12-24, 0.1.1 in development)

(Numbered 22 so that 20 = Help pages and 21 = music and sounds keep the numbers decided on 2026-12-19.)

## Origin

- User, 2026-12-24: inscriptions (`templeInscriptions.png`) and figures (`templeWalls.png`) added to the temple texture in `Blender/NimortalCarved_copy.blend`, with two hand-made UV maps on `temple_facade` (`UVMap_templeInscriptions`, `UVMap_templeWalls`). The 18 random square holes (`build_carved_poc.py`, seed 16) cross the inscriptions; replace them with openings only where the user placed 4 red squares (collection `squares`, `Plane` … `Plane.003`).
- Found by Claude (2026-12-24, read only): the user's two UV maps are hand-made islands, not a planar projection, so `build_carved_poc.py --temple-only` (which rebuilds the facade) would destroy them.

## Decisions

- 2026-12-24 (user): option A, edit the copy in place by script (not a rebuild); holes 0.276 m (size of the red squares); delete the 4 squares afterwards. Help menu discussion postponed until this is done.
- Claude's defaults (to confirm): hole depth as now (cut box from 1.2 m behind the base front to the front); new hole walls get a black spot of the user's two images (no mark); bake map `UVMap` re-made (it is an output); the copy then becomes the master file and `--temple-only` is no longer used on it.

## Steps

- [x] Backup of the copy (scratchpad `holes/NimortalCarved_copy_backup_2026-12-24.blend`, SHA-256 checked).
- [x] Script `Blender/tools/facade_holes.py` (one-shot), applied and saved 2026-12-24 (Blender closed): 18 old holes closed (90 inside faces deleted; 17 openings filled with 20 faces, one per stone plane: two old holes were in flag-pole channels, one straddled a channel edge; all UV maps of the filled faces taken from the coplanar stone, worst fit 1e-6), coplanar faces merged; 4 holes cut at the squares (0.276 × 0.275 m, z 6.125–6.401, depth as before); new inside faces on a black spot of the user's images; squares and collection `squares` deleted; empty material slot left by the Boolean removed; `UVMap` re-made. Facade 214 verts / 144 faces → 120 / 66, no open edges. User's two UV maps kept.
- [x] Renders checked by Claude (scratchpad `holes/dry/`: `before_/after_close.png`, `after_game.png`): old holes gone with no visible seam, inscriptions and figures unchanged, the 4 holes in line with the channel tops.
- [x] User check in Blender (2026-12-24): checked.
- [x] Decision (user, 2026-12-24): game camera stays at x = 71 (`main.tscn`); `main.gd` `cameraOrigin` set back from the user's uncommitted 71.4 to 71.0, so a reset returns the camera to the same place.
- [x] Decision (user, 2026-12-24): `NimortalCarved.blend` stays the master file, replaced with the copy's content (SHA-256 checked; the earlier version is in Git history). `build_carved_poc.py`: full build and `--temple-only` now refuse to run on the existing file unless `--force` (checked: `--temple-only` prints REFUSED, file untouched); `--cliff-only` and `--ground-only` unchanged.
- [x] Temple re-bake (2026-12-24): `bake_carved.py --temple-only` on the new master, 42 s (CUDA); `templeMaterial.png`, `temple_master.png`, `temple_carved.obj` replaced (329 tris, was 487); cliff card untouched. Godot import clean; 17 tests pass. Godot screenshots (play, Guardian, entry cameras; scratchpad `holes/godot/`) checked by Claude: inscriptions, wall figures and the 4 holes show; in the Guardian close-up the inscriptions are a little soft (1024² temple texture magnified).
- [x] `build/nimortal-task22.apk` (60.0 MB; Task 18: 58.7 MB) installed and launched on the A11 (phone screen was off: not checked on the phone by Claude).
- [x] User check on the A11 (2026-12-24): "It looks good".
- [x] Docs EN/ES (README, 02, 04 §6–7, 06), `appStatus.md`; commit, push.

## Result

`NimortalCarved.blend` (master) carries the owner's inscriptions and wall figures with hand-made UV maps; the 18 random holes were replaced by 4 fixed 0.276 m holes by `Blender/tools/facade_holes.py` (one-shot, UV maps kept). `build_carved_poc.py` no longer rebuilds the facade without `--force`. Temple re-baked: 329 triangles. 17 tests pass. Checked by the user in Blender and on the A11.

Noted, not acted on: inscriptions a little soft in the Guardian close-up (1024² temple texture); a dark band on the lintel behind the bust (not compared with earlier builds).

---

# Task 20: Help pages — Completed [x] (2026-12-24, 0.1.1 in development)

## Origin

- Planned 2026-12-19 (Task 19, decision 1A): paginated Help pages in the Help tab, Back / Next and swipe as in Join the Points!, both languages, content from the user.
- User, 2026-12-24: drafts `app/images/NimHelp_page1.png` (legend over a temple render) and `NimHelp_page2.png` (button icons and texts), texts `help_texts.txt` (EN/ES rules) and `help_texts_2.txt` (EN/ES legend), font `app/fonts/GrenzeGotisch-VariableFont_wght.ttf`. Also asked whether the camera flight of `CameraAnimated` should open the Help menu.

## Decisions

- 2026-12-24 (user): option A — static Help pages built in Godot (Labels translated through `es.po`, button textures as icons, still render as the legend's background); the camera flight becomes a separate, later first-launch intro (skippable, with a "Watch intro" button in Help), not part of this task.
- 2026-12-24 (user, 1A 2A 3A 4A 5A): window grows to ≈ 1100 × 620 for both tabs; three pages with a counter (1 Legend, 2 How to play with the vessel and hand picture, 3 Buttons: extinguish, reset, random, exit, settings), user texts kept, new lines drafted by Claude in EN/ES for the user to review; legend over a new still render of the current temple (`CameraRender`) with a dark band behind light text; Grenze Gotisch for the Help pages only, Spanish characters checked, OFL licence file added; "row" / "fila" everywhere.

## Steps

- [x] Sub-decisions from the user (2026-12-24).
- [x] Pictures (2026-12-24): `app/images/help/legend.webp` 1600 × 900 (`Blender/tools/render_help.py`, `CameraRender`, Cycles CUDA 96 samples + denoise, 34 s; WebP because Godot could not load Blender's JPEG); `app/images/help/vessel_selected.png` 360 × 720, transparent, lit and selected vessel (`app/tests/tools/render_help_vessel.gd`, Godot, windowed run); `hand.png` (user's) on top.
- [x] Font: name table of the TTF read: "Copyright 2020 The Grenze Gotisch Project Authors", SIL OFL 1.1. `app/fonts/OFL.txt` added and shipped (`include_filter="fonts/OFL.txt"` in the Android debug preset; checked in the APK).
- [x] Build: `app/scripts/help_pages.gd` on the Help node (pages built in code, English message ids, Grenze Gotisch weight 600 through the Help node's theme only); pages Legend (render, dark band, light text), How to play (vessel + hand, 5 lines), Buttons (5 icons = the lit button pictures); Back / Next, counter "n / 3", swipe ≥ 80 px; Help reopens on page 1. Window 680 × 420 → 1020 × 620 (not 1100: at 1280 px width 1100 covered the right button column). "Coming soon" removed; 18 new entries in `es.po` ("row" = "fila"; "vasija" throughout, the user's button texts said "recipientes"; "iluminados" → "encendidas").
- [x] Tests: new `test_help.gd` (pages, Back / Next, counter, ends, swipe left / right / short drag, reopen on page 1; Spanish text for every help line, no "level", font has á é í ó ú ü ñ Á É Í Ó Ú Ñ ¿ ¡ •, licence file); `test_settings_placeholder` now picks a lit vessel clear of the window's buttons and tab bar (the bigger window covers the board). 19 pass. Mutations: swipe handler disconnected → navigation test fails; one Spanish entry broken → text test fails. Screenshots EN/ES at 1280 and 1560 × 720 checked by Claude.
- [x] A11 (`build/nimortal-task20.apk`, 60.8 MB): Settings button → window → Help tab → legend page; a finger swipe turns to page 2 (adb, screenshots checked by Claude); no Godot errors in logcat.
- [x] User check on the A11 and review of the new texts (2026-12-24): "A11 checked, texts are fine" (vasija / encendidas wording and the 1020 × 620 window accepted).
- [x] Decision (user, 2026-12-24): drafts `NimHelp_page1/2.png` moved from `app/images/` to `drafts/` (not in the APK; their `.import` files deleted; drafts not committed).
- [x] Docs EN/ES (README, 02, 04 §7 and §10, 05 D8), `appStatus.md`; commit, push.

## Result

The Help tab has three pages (The legend, How to play, Buttons) with Back / Next, counter and swipe, EN/ES, Grenze Gotisch with its licence shipped; settings window 1020 × 620. 19 tests pass; checked by the user on the A11 (`build/nimortal-task20.apk`, 60.8 MB). Commits `d82d94d` and the closing commit.

Later (not started): first-launch intro from `CameraAnimated` with a "Watch intro" button in Help; Task 21 music and sounds.

---

# Task 23: Guardian texture with symbols — Completed [x] (2026-12-24, 0.1.1 in development)

## Origin

- Task 16 "Set aside for later" (user, 2026-12-19): review the Guardian's texture.
- User, 2026-12-24: in `NimortalCarved_copy.blend` (now in `Blender/`, untracked) the helmet carries the temple sign (`nimGuardianSign.png`) and the neckdress pendant the double helix (`vaseRelieve.png`), through a second UV map `UVMap_simbolo` and a Bump node; previews `GuardianRender.png`, `GuardianRender2.png` (marble_93, the vessels' texture, on head, helmet and neckdress).
- Found (Claude, 2026-12-24): game helmet / neckdress meshes = the copy's (6,320 / 6,100 tris); unshaded, baked 512² textures. Under the game UV map the symbols would get ≈ 11 × 16 px (helmet) and ≈ 6 × 6 px (helix).

## Decisions

- 2026-12-24 (user): 1C — a new look, not the temple's texture and not the vessels' marble; material still to be chosen.
- 2026-12-24 (user): 2A — re-unwrap helmet and neckdress with large UV islands for the symbols, bake 1024², replace the two meshes in `guardian.tscn`; head and animations unchanged.
- 2026-12-24 (user): 3A — carved symbols.

## Set aside (user, 2026-12-24)

- Music and sound sources: to discuss (Task 21).
- New final-scene video `app/videos/finalScene_v02.mp4`: possible edit or improvement, later.

## Steps

- [x] Read the copy's Guardian nodes; close-up renders of both symbols, as is and with a corrected node chain (2026-12-24).
- [x] Decisions (user, 2026-12-24): white marble; carved symbols; Claude fixes the sign's edges and the nodes.
- [x] Sign edges: `Blender/textures/images/nimGuardianSign_smooth.png` 2036 × 2108 (509 × 527 original kept): 4× upscale, blur, antialiased edge; same coverage (25.9 %).
- [x] `Blender/tools/guardian_material.py` (applied with `--save` to the copy; backup of the 15:21 copy in Claude's scratchpad): one material per piece, procedural white marble (two ridged-noise vein layers, grey, in `nimGuardian` object space: veins continue across head, helmet and neckdress; face veins at 25 %); symbols carved (Bump inverted, 4 mm, chained after the marble bump; groove 30 % darker); old materials kept with a fake user; helmet shade smooth with 964 edges > 35° kept sharp. The remaining stripes on the helmet are its modelled 40–50° bevel rings. Preview `GuardianRender3_marble.png` (Cycles, `CameraGuardian`).
- [x] User (2026-12-24): marble "looks very good"; liked the warm vein tone of `GuardianRender2.png`. Grey / warm / mixed rendered side by side (`GuardianVeins_grey_warm_mixed.png`); decision (user): warm veins, moved off the symbols.
- [x] `--veins` option (default warm: golden ochre, linear 0.42 / 0.25 / 0.10) and `VEIN_OFFSET` (0.79, −0.69, 4.3): found by a search over 60 offsets (flat emission renders of both symbol close-ups; no main or fine vein within 25 % of the symbol size). Copy saved; check renders `GuardianRender4_warm.png`.
- [x] User (2026-12-24): warm version "looks right"; symbols too subtle → accentuate (deeper carving or a colour like the vessels' engravings).
- [x] Groove filled with the vessels' engraving orange (sampled from `vaseMaterial.png`: sRGB ≈ #AC6B30, linear 0.41 / 0.15 / 0.03), replacing the 30 % darkening. Depth 4 vs 8 mm rendered: no visible difference (the symbol mask has a sharp edge, so the bump shows only a thin outline; a sloped wall would be 1–2 px in the 1024² bake). Kept 4 mm; `--depth` option for tests. Copy saved; `GuardianRender5_orange.png` (top: orange, bottom: before).
- [x] User (2026-12-24): orange symbols right; go ahead with the bake.
- [x] `Blender/tools/bake_guardian.py` (copy not saved): helmet / neckdress get a new "bake" UV map (smart project; the faces around the symbol — helmet 130, neckdress 12 — become one planar island at 3.9× texel density: helmet sign ≈ 1,950 px/m, helix ≈ 1,710 px/m, elsewhere ≈ 500 / 430 px/m); head baked on its own UV map (= the low-poly head's, median difference 0.0004). DIFFUSE bake 2048² → 1024² (`app/textures/guardianMaterial.png`, `helmetMaterial.png`, `neckdressMaterial.png`, were 512²; masters `Blender/textures/baked/guardian_*.png`); OBJ export of helmet (6,320 tris) and neckdress (6,100 tris) to `app/meshes/guardian/` in local space (matches the old AABBs). 3–4 min.
- [x] First bake: 3.6 % of the neckdress and 1.7 % of the helmet baked near-black (faces Blender keeps in deep shadow between head and neckdress are visible in the game: two black wedges beside the neck); the face was flat (the helmet ring shaded it). Fix: the three pieces cast no shadows in the bake, plus a 6 cm ambient-occlusion pass at 60 % for relief. Then 2 dark faces (0.0 %).
- [x] `guardian.tscn`: helmet / neckdress meshes = the OBJs (old embedded meshes and their shadow meshes removed; 8.3 → 7.5 MB); materials unchanged (unshaded, same texture paths). Godot screenshots old vs new by Claude: symbols sharp (helmet sign ≈ 35 px in a 1280 × 720 close-up), no wedges; new look warmer and a little softer than the old bake. 19 tests pass. `build/nimortal-task23.apk` (60.5 MB) installed and launched on the A11; no errors in logcat; Guardian checked by Claude in the play view only (the close-up needs a finished game).
- [x] User check on the A11 (2026-12-24): "The Guardian looks good"; the helix on the neck piece is too small to read even in the close-up, accepted ("I don't think there's anything else we can do"). Possible later: draw the helix larger on the pendant (design change).
- [x] Master: the copy still had the pre-Task-22 facade (18 holes, 214 vertices) and the 4 squares (object-by-object comparison). Decision (user, 2026-12-24): option A — keep `NimortalCarved.blend` and bring the copy's Guardian into it: `Blender/tools/merge_guardian.py` (one-shot): nimGuardian, helmet, neckdress (copy positions, `guardianMarble_*`), `CameraGuardian`, the owner's earlier materials kept with a fake user (`helmetMaterial`, `neckdressMaterial`, `preview_marble.001`; the master's plain `preview_marble` stays, the stairs use it). Comparison after the merge: master = copy except the facade (Task 22) and the squares; check render from `CameraGuardian` matches. Backup of the old master in Claude's scratchpad. Tools now run on the master.

- [x] Docs EN/ES (README, 02, 04 §4, §6, §7), `appStatus.md`; commit, push.

## Result

The Guardian is white marble with warm veins and orange carved symbols (helmet sign, neck-piece helix), baked to 1024² textures with large symbol islands; helmet and neck dress are OBJ meshes. Tools: `guardian_material.py`, `bake_guardian.py`, `merge_guardian.py`; `NimortalCarved.blend` stays master with the Guardian merged in. 19 tests pass; checked by the user on the A11. Commits `2cf1b31`, `98117ed`, `3353385`, `2df9bfe` and the closing commit.

Open: helix on the neck piece small on the phone (accepted). The owner's `Blender/NimortalCarved_copy.blend` remains untracked as a scratch file; preview renders `GuardianRender*.png`, `GuardianVeins_grey_warm_mixed.png` in the project root are untracked.

---

# Task 24: Own final scene (statues around a fountain) — Completed [x] (2026-12-25, v0.1.1)

## Origin

- User, 2026-12-24: AI clip `app/videos/finalScene_v02.mp4` (CapCut AI: watermark, licence to check, sparkles fall instead of rising, cold grey cave, small AI artefacts; mp4 not playable by Godot). User asked whether our own scene could be built from `Blender/finalScene_reference_01.blend`, `fotograma1.jpeg`, `fotograma2.jpeg` (start and end frames of the clip) and `statue.jpeg` (front view of a robed male statue).
- Found (Claude, 2026-12-24): `finalScene_reference_01.blend` (untracked) holds a male and a female body (21,160 tris each + Multires level 3, rigs of 706 bones, no materials, no robes); the male wears the Guardian's helmet and neckdress, the female a tall cap (Cylinder + Lattice) and a neckdress. Body names suggest Blender's "Human Base Meshes" pack (to confirm by the user).

## Decisions

- 2026-12-24 (user): option B — build the ending in Godot: statues, cave and fountain base modelled in Blender and baked into textures (pipeline of Tasks 16 and 23); fountain as a Godot shader with rising sparkles; Godot camera moves between two keyframes (as in the clip). Replaces the video.
- 2026-12-24 (user): Greek-key motifs on the robes may be replaced by something that fits the game better, or left out; to discuss.
- 2026-12-25 (user): the base bodies are Blender's "Human Base Meshes" (CC0 according to CG Channel, 2023-06-28; the licence text in the bundle itself not checked).
- 2026-12-25 (user): 2A plain robes, folds only, no motifs; 3A the female keeps the tall cap; 4A four poses, two per body, as in `fotograma1/2.jpeg`; 5A `finalScene_v02.mp4` moved from `app/videos/` to `drafts/`.
- 2026-12-25 (user): four distinct poses. `male_pose1` as in `statue.jpeg` (right hand open on the chest, left arm raised, palm to the sky); `female_pose1` = the pose already in the file; proposed `male_pose2` (`male_pose2.png`: one arm relaxed, the other raised to the sky) and `female_pose2` (`female_pose2.png`: hands together in prayer), to confirm after the previews.
- 2026-12-25 (user): `male_pose1` v3 approved (fingers together, smaller and deeper neckpiece, sash under it); poses of `male_pose2` and `female_pose2` fine.
- 2026-12-25 (user): the three other statues approved; female cap lowered and widened to cover the scalp; `female_pose1` keeps the raised index, relaxed right hand closed; helmet stays open at the back; placement: both `pose1` in front, both `pose2` behind; old test files deleted.
- 2026-12-25 (user): cave in warm sandstone, dark at the edges; statues in the Guardian's white marble with warm veins; orange-gold light and sparkles; wet floor with the reflection painted into the texture; stalactites, a few stalagmites and loose rocks; statue models and reference file committed to Git (LFS).
- 2026-12-25 (user): the camera moves towards the fountain. In the clip the first frame is `fotograma2.jpeg` (far) and the last is `fotograma1.jpeg` (near).
- 2026-12-25 (user): cave draft approved with corrections (veins, stalagmites, sparkle colour); veins on the robes, almost none on faces and arms; camera move of 45 cm; walls slightly brighter; push to GitHub.
- 2026-12-25 (user): baked look approved; camera move of 8 s with slow start and stop; afterwards the camera stays, the sparkles keep rising and the reset button appears.
- 2026-12-25 (user, second round; replaces the sandstone, marble and gold choices above): all stalagmites removed; cool white light with grey rock; statues between white marble and the aged stone of variant 4; colour controls (light colour, tint, brightness) in Godot. Lens undecided: 35, 45 or 48 degrees.
- 2026-12-25 (user): lens of 45 degrees; second look approved for the bake and the game, with colour controls.
- 2026-12-25 (user): final scene looks good; asked for faster sparkles with the speed as a scene parameter, and to close the gap between the rim of the vessels and their fire.
- 2026-12-25 (user): ending and vessel fire approved on the A11; old video deleted from the project (it stays in the Git history); Guardian to be lowered a little and moved forward, so that the neck symbol hangs in front of the lintel.
- 2026-12-25 (user): Guardian position approved; black band behind the Guardian to be fixed; then the documentation.
- 2026-12-25 (user): black band fix approved; cave scene file `Blender/finalScene_cave_v3_lens45.blend` added to Git; the user's own pending edits stay uncommitted.

## Plan (to confirm)

- [x] Session 1, first step: one test robe on the male body, reviewed by the user (`male_pose1` v3 approved, 2026-12-25).
- [x] `male_pose2`, `female_pose1`, `female_pose2` dressed and approved (2026-12-25).
- [x] Session 1: robes (cloth simulation on each posed body, applied) and poses for four statues.
- [x] Session 2, first step: cave draft with the four statues, both camera positions (2026-12-25); approved by the user with corrections.
- [x] Session 2, second step: corrections, reduced meshes (47,000 triangles) and baked textures (2026-12-25); approved by the user.
- [x] Session 2: cave, fountain base, floor; decimate statues (≈ 8,000 tris each) and bake.
- [x] Session 3, first step: `finalScene.tscn` in 3D (camera move, fountain shaders, fade, reset button after the move); 20 tests pass; A11 60 fps (2026-12-25). User check on the phone pending.
- [x] Session 3, remaining (2026-12-25; video file, docs EN/ES, `appStatus.md`): `finalScene.tscn` in 3D: camera move, fountain shader, fade and reset button kept; A11 frame-rate check; docs.

## Result

The game ends in our own 3D scene: four statues around a fountain of light in a cave, 60 fps on the A11. The video is deleted (debug APK 57.8 MB). Colours, brightness and sparkle speed are scene parameters. Also fixed: the gap between vessels and fire, the Guardian's place on the lintel and the black band behind him. 23 tests pass. Approved by the user on 2026-12-25. Not checked: cold start time; the Guardian close-up after a game on the phone with the last build; the rebuild commands of document 04 section 8 run again from start to end.

# Task 21: Music and sounds — Completed [x] (2026-12-27, v0.1.1)

## Origin

- Planned with the settings window (Task 19, 2026-12-19): music, volume, sounds on/off, saved in the autoload `Settings` (`user://settings.cfg`).
- User, 2026-12-25: will try to have some audio resources ready for the next session.

## State of the project (checked 2026-12-25)

- The game has no audio yet: no audio player in any scene or script of `app/`.

## Decisions

User, 2026-12-27:

1. `deleteVase`: first block of the original only, shortened with a fade-out.
2. `playerWin` / `playerLose` name the player's result, as the Guardian's animations do.
3. One door sound, `templeDoors`; `stone_door.ogg` deleted by the user.
4. The solver's turn uses the same select and put-out sounds as the player.
5. Settings: separate Music and Sounds sliders, 0 = off.
6. Originals in `audio_sources/` (sources and licences in its `README.md`), trimmed copies in `app/audio/`.
7. The user's uncommitted edits are committed first, after Claude shows the diff.

## Open questions for the user (answered 2026-12-27, see Decisions; licences confirmed)

1. Which files, where do they come from and under which licence? The app is meant for Google Play, so each file needs a licence that allows commercial use, and credits if it asks for them.
2. Which moments get a sound? Candidates: select a vessel, put out a fire, solver's turn, buttons, Guardian (win / loss), temple doors, final scene (fountain).
3. Music: one track for the whole game, or a different one for the final scene?
4. Settings: one switch or volume for everything, or music and sounds separately?

## Proposal (Claude, to confirm)

- WAV for short sounds, OGG for music and long loops; two audio buses, Music and Sounds.
- The user's original files go in a folder outside `app/`, so that only the ones in use reach the APK.

## Steps

- [x] User: audio files with source and licence of each (2026-12-27; Pixabay licence for seven, CC0 for `backgroundMusic` and `templeDoors`; see `audio_sources/README.md`).
- [x] Files measured and trimmed (2026-12-27; by measurement, not by ear).
- [x] User listened to the trimmed copies: fine (2026-12-27).
- [x] Buses, players, sliders and tests (2026-12-27): autoload `Audio`, `default_bus_layout.tres`, volumes in `Settings`. Start values chosen by Claude: music 0.5, sounds 1.0 (the user asked for no change). 26 tests pass.
- [x] First user check by ear on the A11 (2026-12-27): selection sound lowered, doors matched to their sound, gong added.
- [x] Documentation EN/ES and `appStatus.md` (2026-12-27).
- [x] User check of the gong on the A11: moment (when the last fire is out) and length approved (2026-12-27).

## User feedback on the first build (2026-12-27; loss heard, no win yet)

- `selectVase` 25 % lower: done (`nimortal-task21b.apk`).
- `backgroundMusic` stays for now: its wind / reverberation covers the rest of the track; the user may bring another one.
- `playerWin` and `playerLose` stay for now; the user is looking for alternatives.
- Wanted: a special sound when the user puts out the last vessel and wins. Open: the file and the exact moment.
- User won a game (correction, 2026-12-27): the door sound ended before the doors. Decision: new sound `templeDoors2` ("Tectonic Passage"), and the doors move for exactly as long as their sound. Done: seconds 7.6 to 10.0 of the file, 2.4 s; the screen fade follows (5.4 s). Build `nimortal-task21c.apk`.
- The user is still looking for the victory sound.
- Doors approved by the user on the A11 (2026-12-27).
- Victory sound: user's `gong.wav` (2026-12-27), 3 s with a long fade-out, starts when the last fire is out (moment A, approved). Build `nimortal-task21d.apk`.

## Result

The game has music, sounds and two volume sliders; the doors move for as long as their sound lasts; a gong marks the player's win. Documentation EN/ES and `appStatus.md` updated. 26 tests (the time-based `test_sparkle_speed` failed once while an export was running, and passes alone). Last build: `build/nimortal-task21d.apk`, 63.5 MB. Approved by the user on the A11 on 2026-12-27.

Set aside, only if the user finds better files: `backgroundMusic` (its wind / reverberation covers the track), `playerWin`, `playerLose`. Steps: original in `audio_sources/` with its line in `README.md`, trimmed copy in `app/audio/` with the same name.

### Update 2026-12-29: new game music

- User: `backgroundMusic2.ogg` ("Ancient Odyssey", ONECinematicStudio, Pixabay) replaces the game music; lower volume; the pause at the loop is fine; game and final-scene music equally loud.
- [x] In the game as `app/audio/backgroundMusic.ogg`; `audio.gd` plays it at -3.0 dB and the final track at -1.7 dB (both measured at -13.4 LUFS). 26 tests pass.
- [x] User check on the A11 (`nimortal-music2b.apk`): final-scene music sounds softer than the game music.
- User, 2026-12-29: final-scene music 15 % louder (-1.7 to -0.5 dB); the game music cuts out with the gong, silence until the final scene. Done, 26 tests pass.
- Final-scene track equalised for the phone speaker (user, 2026-12-29: option A, medium: bass -6 dB, treble +4 dB; command in `audio_sources/README.md`). 26 tests pass.
- [x] User check on the A11 (`build/nimortal-music2d.apk`): silence after the gong, final-scene music: approved (2026-12-29).
- Still set aside: `playerWin`, `playerLose`.

---

# Task 25: Store build for Google Play — In progress (opened 2026-12-29)

## Origin

- User, 2026-12-29: option A, store build (release package, signing, AAB, both ABIs), so that the 14-day closed test can start early. Reference: `GODOT_ANDROID_PLAYBOOK.md` §0–§3, §6.

## State of the project (checked 2026-12-29, files only)

- Google Play asks for target API 36 (Android 16) for new apps and updates since 2026-08-31 (Play Console help 11926878; extension forms ended 2026-11-01). The Android template of Godot 4.5.1 has compile/target SDK 35; the one of 4.7.2 has 36. Godot 4.7.2 and its templates are installed, and the previous app was published with it.
- Installed: JDK 17, SDK platform 36, build-tools 36.1.0 (what 4.7.2 asks for). Platform 35 and build-tools 35.0.0 (what 4.5.1 asks for) are not installed.
- `export_presets.cfg`: only debug presets (package `com.msalvide.nimortal.debug`, armeabi-v7a, no Gradle). No release preset, no Gradle template (`app/android/`), no upload key set up for this app as far as the project shows.
- The app icon is still Godot's default (`icon.svg`); no launcher icons set. No `config/version`. No store folder (listing, graphics, privacy policy).
- Orientation is not set in `project.godot`: Godot's default is landscape.

## Decisions (user, 2026-12-29)

1. Godot: upgrade to 4.7.2, tried first in a separate copy.
2. Package name `com.msalvide.nimortal` (permanent after the first upload); public name `Nimortal`.
3. First closed-test build without ads; ads added during the 14 days.
4. Icon: Claude renders candidates from the game, the user picks.
5. Version 0.9.0 (code 1) for the tests, 1.0.0 for production.

## Steps

- [x] Decisions 1–5 (2026-12-29).
- [x] Godot upgrade (2026-12-29): tried in a separate worktree, then applied (one line in `project.godot`). 26 tests pass; five views look the same in both versions. A11, 4.5.1 against 4.7.2: cold start 5.4–5.6 s against 5.4–5.7 s; game 57–58 against 56–58 fps; final scene 60 against 60 fps; Back and reopening work. `test_sparkle_speed` failed once in the trial (right after a busy phase) and passed the next five times: timing, not the engine.
- [x] Icon and version (2026-12-29): user chose A, the Guardian; made by `store/tools/make_icon.sh` (launcher layers in `app/icon/`, 512 px in `store/graphics/`), Godot's default icon removed; `config/version` and presets at 0.9.0. 26 tests pass; `build/nimortal-0.9.0-debug.apk` on the A11.
- [x] Gradle template and release preset (2026-12-29): test bundle `build/nimortal-0.9.0-test.aab` built in 182 s (80 MB with both ABIs, debug signature, not for upload). Checked: package `com.msalvide.nimortal`, 0.9.0 (1), min 24, target 36, landscape, `appCategory="game"`, no permissions, both ABIs, arm64 libraries aligned to 16 KB, no tests inside. Not installed on a phone. `nimGuardian.glb` (5 MB before compression, used by no scene) still goes in: could be excluded.
- [x] Upload key (2026-12-29): created by the user, outside the project; path and password only in `app/.godot/export_credentials.cfg` (ignored by Git). SHA-256 starts `3A:C4:A9:0F`. Backup confirmed by the user (2026-12-29).
- [x] Signed bundle `build/nimortal-0.9.0-1.aab` (75 MB, 80 s to build, 2026-12-29): signature verified with the upload key, 0.9.0 (1), min 24, target 36, landscape, no permissions, not debuggable, both ABIs.
- [x] Release version on the A11: same preset exported as APK (`build/nimortal-0.9.0-1-release-test.apk`), installed; starts without errors, cold start 2.6–2.7 s (debug 5.4–5.7 s), Back and reopening work. User played it: all good (2026-12-29). Uninstall it before installing from Play: other signature.
- [x] User: draft app in Play Console; the 12 testers × 14 days apply to this app too (2026-12-29).
- [x] User: internal test published (2026-12-30), version 0.9.0 (1), bundle taken from the Play Console library (it was already uploaded the day before; a second upload is refused: "version code already used").
- [x] Store material (2026-12-29), approved by the user. Decisions 1–5: graphics OK, fountain screenshot kept, policy on `msalvide.github.io`, same name and contact as *Join the Points!*, target age 13+. Listing EN/ES in `store/store_listing.md` (length limits checked), six screenshots per language (1920 × 1080), feature graphic (1024 × 500), privacy policy EN/ES in `store/privacy/` (templates without contact data; `store/tools/make_privacy_pages.sh` fills them into `build/site/`). Claims checked in the code: only language and two volumes are saved, no network calls. In random mode 92.5 % of the boards can be won; the default board cannot, and the text does not promise it. User (2026-12-29): text changed, no mention of the unwinnable first board nor of the mathematical theory.
- [x] Privacy pages uploaded by the user (2026-12-29): https://msalvide.github.io/nimortal-privacy.html and `nimortal-privacy-es.html`, both answer 200 and match `build/site/`.
- [x] Store listing filled in three languages, AI label on the pictures except the fountain; content rating done: all ages (user, 2026-12-29).
- [x] User: "App content" has nothing pending (2026-12-30); saved category and contact details not checked by Claude. Remaining forms in Play Console (answers in `store/play_console_answers.md`): privacy policy, app access, ads, target audience, data safety, advertising ID, government, financial, health; category Board; contact details.
- [x] Version installed from Play on the A11 (2026-12-30): 0.9.0 (1), 32-bit split, cold start 2.3 s (three starts), no engine errors, Back and reopening work. New permission `CHECK_LICENSE`, not in our bundle (probably added by Google Play's protection). User: a loss, a win in random mode and the saved settings, all OK. Not tested: a 64-bit phone.
- [ ] User: closed test with at least 12 testers opted in for 14 days in a row; starts 2027-01-02 with the testers of *Fourteen*.
- [x] User: Play Console → Store settings → contact details → website `https://msalvide.github.io` (found empty and filled on 2027-01-01). AdMob looks for `app-ads.txt` there.
- [ ] User, after the production release: AdMob → Nimortal → "Add store" → `com.msalvide.nimortal`; `app-ads.txt` tab → "Check for updates"; wait for the AdMob app review. Until then AdMob limits the ads of Nimortal.
- [x] Docs EN/ES, `appStatus.md`, playbook up to date (2026-12-29); to repeat when the task closes.

---

# Task 26: Ads (AdMob) — Completed [x] (2026-12-31, v0.9.1)

## Origin and decisions

- User, 2026-12-29: an ad every 4 games; added during the 14 days of the closed test, so that the testers try it before production.
- Undecided: a one-time purchase that removes the ads (Claude recommends deciding after launch).
- Decided 2026-12-31 (user): yes, USD 1.00, see Task 27.

## Proposal of Claude, confirmed by the user (2026-12-30)

- Full-screen ad (interstitial) as a new game starts; never during play, never between a win and the final scene.
- Only games with at least one move count, so that resetting to look for a good random board shows no ads.
- No ad available or no connection: the game goes on.

## Steps

- [x] User: AdMob app and interstitial ad unit "Interstitial new game" (2026-12-30); IDs in `project.godot` and `ads.gd`. `app-ads.txt` of *Join the Points!* already covers Nimortal (same account).
- [x] User: GDPR message for Nimortal published (2026-12-30): English and Spanish, "Do not consent" in the 32 countries and the rest of the world.
- [x] Plugin, code and tests, with Google's test ads (2026-12-30): Poing Studios AdMob v5.1.0 copied from *Join the Points!* without iOS binaries, C#, samples and other ad networks (1.9 MB before trimming the assets); autoload `Ads` (`app/scripts/ads.gd`) listens to the reset button, not to the scene change, so Exit shows no ad; "Privacy options" button in Settings, visible only where Google requires it; all three presets use Gradle, which the plugin needs. 30 tests pass (4 new in `test_ads.gd`); counting every reset makes two of them fail.
- [x] Consent on the A11, set as if in Europe (2026-12-30): message at start in Spanish; refusing is saved; an ad is still requested; "Privacy options" reopens the message. "Do not consent" shows on this phone only with the rest of the world included, because it is in Argentina.
- [x] Debug build on the A11 (`build/nimortal-ads1.apk`, 2026-12-30): test ad exactly after the fourth played game; music paused during the ad and back after closing it; without Wi-Fi the game goes on, no crash; 57–58 fps, the same as the Play version. Start 6.6–6.9 s (debug builds before: 5.4–5.7 s; first start after installing 10.3 s). During the first seconds of the test ad Back did not close it; its X did.
- [x] Privacy policy approved by the user; pages dated 2026-12-30 in `build/site/` (the previous ones in `build/site_2026-12-29/`). Version 0.9.1 (user).
- [x] Signed bundle `build/nimortal-0.9.1-2.aab` (76.5 MB, 2026-12-30): upload key verified, 0.9.1 (2), min 24, target 36, landscape, both ABIs, `AD_ID` permission, Nimortal's AdMob app ID, no tests, `nimGuardian.glb` left out. 30 tests pass.
- [x] Policy pages online, identical to `build/site/` (2026-12-30). Data safety form saved by the user, preview compared with the prepared answers; not sent for review yet.
- [x] User: Ads and Advertising ID forms, bundle 2 on the closed test; 3 changes (release 2, Ads, Data safety) sent for review (2026-12-31). The old 0.9.0 on the internal test, without `AD_ID`, blocked the release: internal track paused.
- [x] Approved and published on the closed test (2026-12-31, 15:45).
- [x] User: bundle 2 on the internal test; A11 updated from Play (2026-12-31).
- [x] Real ad on the A11 (2026-12-31, version from Play): on the fourth reset, music stops during the ad and comes back (user); the log shows one ad and no errors.
- [x] Version from Play on the A11 (2026-12-31): 0.9.1 (2), `AD_ID` granted, no engine errors; start 2.5 s in three starts, 3.2 s the first time after installing (0.9.0 without ads: 2.3 s). No consent message: Google reports that the GDPR does not apply on this phone (Argentina).
- [x] Privacy policy and the Ads, Data safety and Advertising ID forms, before sending the bundle (2026-12-31).

---

# Task 27: One-time purchase that removes the ads — In progress (opened 2026-12-31)

## Origin and decisions

- User, 2026-12-31: yes, offer an ad-free version for a single payment of USD 1.00 (this closes the "undecided" point of Task 26).

## Findings (2026-12-31, files only)

- *Join the Points!* already has a one-time purchase (`app/scripts/store.gd`, Google Play Billing plugin 3.3.0); it can be adapted. Flow and console steps: `GODOT_ANDROID_PLAYBOOK.md` §5 and §6.
- To redo in Nimortal: `ads.gd` (no ads for owners), a purchase button and a restore button, privacy policy (it says "no purchases"), Data safety (purchase history), content rating (digital purchases), app access (a promo code for the reviewers).

## Decisions (user, 2026-12-31)

1. Purchase inside the free app.
2. 0.9.1 with ads goes out first; the purchase comes in 0.9.2, during the closed test.
3. Purchase button in the Settings tab only.

## Steps

- [x] Decisions 1–3 (2026-12-31).
- [x] Plan and product ID `remove_ads` approved (user, 2026-12-31).
- [x] Step 1, code (2026-12-31): Billing plugin 3.3.0 from *Join the Points!*; autoload `Store` (`app/scripts/store.gd`), result kept in `Settings.ads_removed` for offline play; `Ads` asks nothing and shows nothing to owners, and starts again after a refund. Debug builds buy without paying. 34 tests pass (4 new, against a fake Google Play); breaking the code in three ways makes them fail. Not checked yet: the real store.
- [x] Step 2 (2026-12-31): "Remove ads" with the price of Google Play and "Restore purchase" in the Settings tab, with messages for a pending payment, no purchase and no connection; an owner sees a thank-you line. English and Spanish. Debug builds show a sample price and an "Undo (test build)" button. 35 tests pass; screenshots checked by Claude.
- [x] Step 3, user (2026-12-31): look, behaviour and Spanish texts approved on the A11 (`build/nimortal-task27b.apk`, simulated purchase, ads back after the undo).
- [x] Step 4 (2026-12-31): policy approved by the user, pages dated 2026-12-31 in `build/site/` (previous ones in `build/site_2026-12-30/`); console answers in `store/play_console_answers.md`; docs EN/ES updated.
- [x] Policy pages online, identical to `build/site/` (2026-12-31). Bundle 3 on the internal test (user).
- [x] Step 5 (2026-12-31): signed bundle `build/nimortal-0.9.2-3.aab` (77.1 MB, 107 s): upload key verified, 0.9.2 (3), min 24, target 36, both ABIs, `BILLING` and `AD_ID` permissions, no tests. 35 tests pass. The export that did not close: Godot's console waits for the Gradle daemon; with `GRADLE_OPTS=-Dorg.gradle.daemon=false` it ends by itself (playbook §2).
- [ ] Step 6, user: upload it, create the USD 1.00 product and a promo code for the reviewers, add the own account as license tester.
- [ ] Step 7, together: test purchase on the A11, refund, ads back.
- [x] Product `remove_ads` active, license testing set, bundle 3 on the internal test (user, 2026-12-31).
- [x] Bundle `build/nimortal-0.9.2-4.aab` built and checked (2027-01-01): black screen fix and price at start; 38 tests pass. Not uploaded yet.
- [ ] Step 7, real store on the A11 (2026-12-31, in progress): the test purchase was registered. Price missing on the button: fixed (`374193a`, 36 tests), goes in the next bundle. **Black screen after buying: fix made on 2027-01-01 (the loaded ad is no longer destroyed), one good purchase by USB; to confirm with the Play version before the Alpha release.** Price asked again when Settings opens. Still to check: state after a restart, no ads, refund. Details in `ongoing_conversation.md`.
