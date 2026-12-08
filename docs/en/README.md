# Nim (provisional name "Nimortal") — Technical Reference

Language: **English** · [Español](../es/README.md)

Analysis date: 2026-12-05 · Project state analysed: `appStatus.md` entry "Version 0.1.1" (05/12/2026) · Engine: Godot 4.5.1 (Mobile renderer).

This documentation describes the application **as it is implemented**, not as it is intended to be. Where the preliminary descriptions (`CLAUDE.md`, `appStatus.md`) differ from the code, the difference is reported explicitly (see [05 — Issues, discrepancies and recommendations](05_issues_and_recommendations.md)).

## Contents

| # | Document | Topics |
|---|---|---|
| 01 | [Overview and project structure](01_overview_and_structure.md) | What the app does, directory hierarchy, entry points, naming conventions, asset inventory |
| 02 | [Godot architecture](02_godot_architecture.md) | `project.godot`, autoloads, scenes and node hierarchies, scripts, signals, UI, animation, scene flow |
| 03 | [Game logic and the Nim algorithm](03_game_logic_and_algorithm.md) | Board model, selection, turns, end of game, default and random boards, Bouton's theory and its implementation |
| 04 | [Rendering, assets and configuration](04_rendering_assets_and_configuration.md) | Renderer settings, lights, materials, shader, particles, meshes, video, performance, requirements to open/run |
| 05 | [Issues, discrepancies and recommendations](05_issues_and_recommendations.md) | Discrepancies with the specs, defects, risks, open questions, advisory recommendations |
| 06 | [Art budget for the low-poly redesign](06_art_budget.md) | Limits for lights, shadows, materials, triangles and textures on the reference phone (added 2026-12-08, English only) |

## Evidence labels

Every important statement carries one of these labels:

| Label | Meaning |
|---|---|
| **[Code]** | Verified by reading the source files (`.gd`, `.tscn`, `.godot`, `.import`). |
| **[Sim]** | Verified by an independent simulation of the algorithm, transcribed line by line from `main.gd` (Node.js, run outside the project, no files written). |
| **[Inferred]** | Deduced from the code and from documented Godot engine behaviour, but not observed in a running app. |
| **[Unverified]** | Could not be checked (for example: needs running the app, viewing a video or a device test). |

## How this analysis was done (and its limits)

- All project files were treated as **read-only**. Godot and Blender were **not opened or run**, because opening the editor can re-import assets and rewrite `.godot/` metadata and `.import` files.
- Consequently, **no statement about runtime behaviour has been observed in the running application**. Runtime claims are labelled [Inferred] or [Unverified]. A runtime verification checklist is given in document 05.
- Scene files were read as text. The very large scenes (up to 227 MB) were inspected through their structural lines (resources, nodes, connections), not the embedded mesh data.
- The mathematical algorithm was checked exhaustively over every possible board (8,100 states) with a faithful re-implementation [Sim].
- The two `.ogv` videos were inspected only for metadata (`ffprobe`); their visual content was not viewed.
- The `Blender/` directory is empty: no `.blend` source files were available to analyse.

## Quick facts

| Item | Value | Label |
|---|---|---|
| Engine | Godot 4.5.1 stable (`config/features = "4.5", "Mobile"`) | [Code] |
| Renderer | `mobile` (Forward Mobile) | [Code] |
| Main scene | `res://scenes/main.tscn` | [Code] |
| Autoloads | `EventBus`, `SceneManager` | [Code] |
| Scripts | 7 GDScript files, ≈ 460 lines in total (`main.gd` alone: 345) | [Code] |
| Board | 4 rows, 34 playable vessels ("vases"); capacities 8, 9, 8, 9 in code order (9, 8, 9, 8 seen from the camera) | [Code] |
| Default board | 2, 3, 6, 7 active in code order (7, 6, 3, 2 from the camera); nim-sum 0 (safe) | [Code] [Sim] |
| Solver | Bouton's nim-sum strategy; random move when the board is safe | [Code] [Sim] |
| Project size | `app/` ≈ 1.7 GB (930 MB of it is the `.godot/` cache; 333 MB are text scenes) | [Code] |
