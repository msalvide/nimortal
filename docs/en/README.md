# Nim (provisional name "Nimortal") — Technical Reference

Language: **English** · [Español](../es/README.md)

Revision date: 2026-12-29 (Task 25) · Project state: version 0.9.0 in preparation for the closed test, after Tasks 2–24 (Task 25 in progress) · Engine: Godot 4.7.2 (Compatibility renderer).

This documentation describes the application **as it is implemented**. It was first written on 2026-12-05 (Task 1) from a read-only analysis. On 2026-12-17 it was revised after the changes of Tasks 2–10: Git, scene management, the first phone builds, the shader fire, the low-poly redesign without lights, the low-poly Guardian and the clean-up. The 2026-12-05 version is in the Git history (commit `ab9933b`). Where the preliminary descriptions (`CLAUDE.md`, `appStatus.md`) differed from the code, the difference and the owner's decision are recorded in [05 — Issues, discrepancies and recommendations](05_issues_and_recommendations.md). On 2026-12-19 documents 02, 03, 04 and 06 were updated for Task 16 (carved temple and cliff card, zoomed camera, button column on the right, 3D at 75 %, soft fire edge), and 02 and 04 for Task 17 (bronze doors, symbol removed from the wall), and 02, 04 and 05 for Task 18 (Settings button and placeholder, Back closes it), and 01–05 for Task 19 (Settings window with tabs, language selection, `Settings` autoload).  On 2026-12-24 02, 04 and 05 were updated for Task 20 (Help pages), and 02 and 04 for Task 23 (Guardian texture). On 2026-12-25 they were updated for Task 24 (3D final scene), and on 2026-12-27 01–05 for Task 21 (music and sounds).

## Contents

| # | Document | Topics |
|---|---|---|
| 01 | [Overview and project structure](01_overview_and_structure.md) | What the app does, directory hierarchy, entry points, naming conventions, asset inventory |
| 02 | [Godot architecture](02_godot_architecture.md) | `project.godot`, autoloads, scenes and node hierarchies, scripts, signals, UI, animation, scene flow |
| 03 | [Game logic and the Nim algorithm](03_game_logic_and_algorithm.md) | Board model, selection, turns, end of game, default and random boards, Bouton's theory and its implementation |
| 04 | [Rendering, assets and configuration](04_rendering_assets_and_configuration.md) | Renderer settings, materials, shaders, fire, meshes, Blender tools, final scene, performance, Android export, requirements |
| 05 | [Issues, discrepancies and recommendations](05_issues_and_recommendations.md) | Discrepancies and their resolution, defects with status, open questions, recommendations |
| 06 | [Art budget for the low-poly redesign](06_art_budget.md) | Limits for lights, materials, triangles and textures on the reference phone, and the measured result |

## Evidence labels

Every important statement carries one of these labels:

| Label | Meaning |
|---|---|
| **[Code]** | Verified by reading the source files (`.gd`, `.gdshader`, `.tscn`, `.godot`, `.cfg`). |
| **[Test]** | Observed in the running app: a headless Godot run of the real scenes (throwaway scripts, not in the project), a check by the owner in the editor, or a measurement on the reference phone. The date is given where it matters. |
| **[Sim]** | Verified by an independent simulation of the algorithm, transcribed line by line from `main.gd` (Node.js, run outside the project, 2026-12-05). |
| **[Inferred]** | Deduced from the code and from documented Godot behaviour, but not observed. |
| **[Unverified]** | Could not be checked. |

## How this documentation was produced (and its limits)

- 2026-12-05 (Task 1): project files read only; Godot and Blender were not run.
- Tasks 2–10 (2026-12-08 to 2026-12-17) ran the project. Godot 4.5.1 was used headless (import, export, test scripts) with the editor closed. The owner tested in the editor. Debug builds were measured on the reference phone, a Samsung Galaxy A11 (Adreno 506, 32-bit Android 12). Those results are labelled [Test]. Headless runs draw nothing, so they check behaviour and timing, not the look. The look was checked by the owner.
- The algorithm checks [Sim] were made on the 2026-12-05 code. The solver logic has not changed since: only the way vessels are highlighted and put out changed (compared by reading, 2026-12-17).
- Scene files were read as text; meshes were counted from their `index_count`/`vertex_count` entries.

## Quick facts

| Item | Value | Label |
|---|---|---|
| Engine | Godot 4.7.2 stable (`config/features = "4.7", "GL Compatibility"`) | [Code] |
| Renderer | `gl_compatibility` (OpenGL ES 3 / OpenGL 3.3), also on phones | [Code] |
| Name | `config/name = "Nimortal"`, `config/version = "0.9.0"` | [Code] |
| Main scene | `res://scenes/main.tscn` (`res://tests/perf_probe/perf_probe.tscn` with the `perfprobe` feature tag) | [Code] |
| Autoloads | `Settings`, `EventBus`, `Store`, `Ads`, `Audio`, `SceneManager` | [Code] |
| Scripts | 10 GDScript files, 1,141 lines (`main.gd`: 368); 6 shaders; project tests (runner + 8 test files) and the perf probe in `tests/` | [Code] |
| Board | 4 rows, 34 vessels; capacities 9, 8, 9, 8 counted from the camera (code order 8, 9, 8, 9) | [Code] |
| Default board | 7, 6, 3, 2 active counted from the camera; nim-sum 0 (safe) | [Code] [Sim] |
| Solver | Bouton's nim-sum strategy; random move when the board is safe | [Code] [Sim] |
| Scene | No lights; every surface unshaded with baked textures; ≈ 111 k triangles; final scene ≈ 48 k | [Code] |
| Reference phone (2026-12-27) | 54–58 fps in the main view with the 3D at 75 %, 60 fps in the final scene, cold start ≈ 5.1 s (Task 16), debug APK 63.5 MB (Task 21), full screen on 19.5:9 | [Test] |
| Repository | Private GitHub `msalvide/nimortal`, branch `main`, Git LFS for binaries | [Code] |
| Project size | `app/` 60 MB without the `.godot/` cache (938 MB) | [Code] |
