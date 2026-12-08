# 05 — Issues, discrepancies and recommendations

Language: **English** · [Español](../es/05_issues_and_recommendations.md) · [Index](README.md)

Severity scale: **High** = wrong behaviour or crash in normal use; **Medium** = wrong behaviour in some situations, or a serious risk for the mobile release; **Low** = cleanliness, maintainability, minor visual issue.

## 1. Discrepancies between the preliminary documents and the implementation

| # | Source statement | Implementation | Label |
|---|---|---|---|
| D1 | `CLAUDE.md`: rows have capacities 9, 8, 9, 8. | `vasesMaxByRow = [8, 9, 8, 9]` indexed from the temple; equal to 9, 8, 9, 8 when counted from the camera. The counting direction is not stated in either place. In addition, an extra non-playable vessel makes the third row seen from the camera *look* like 9 vessels. | [Code] |
| D2 | `CLAUDE.md`: default board 7, 6, 3, 2 active. | `symbolsForRows = [2, 3, 6, 7]` in code order = 7, 6, 3, 2 from the camera. Safe (nim-sum 0), as stated. | [Code] [Sim] |
| D3 | `appStatus.md`: `deleteButton` "pressing it deselects all currently selected vessels". | The delete button **extinguishes** the selected vessels: it is the button that commits the player's move. There is no "deselect all" function. | [Code] |
| D4 | `appStatus.md`: `randomButton` "When active, the game board resets with a randomized configuration". | The button is a toggle; pressing it does not reset. The next press of reset builds a random board while the toggle is on. | [Code] |
| D5 | `appStatus.md`: in `finalScene`, `quitButton` "returns the game to the start screen". | In `finalScene` the **reset** button returns to the main scene; the quit button calls `get_tree().quit()` (and errors first, see B3). | [Code] |
| D6 | `appStatus.md`: outcome labels "are currently set to be invisible". | `resultLabel` is hidden in the scene and at reset, but `_end_game()` sets `visible = true` with "YOU WIN"/"YOU LOSE". | [Code] |
| D7 | `appStatus.md`: "When a game session ends, the application transitions to different scenes based on the outcome." | Only a win changes scene. A loss stays in `main` (camera on the Guardian) until reset. | [Code] |
| D8 | `appStatus.md`: `settingButton` "currently non-functional". | Correct; also it is placed at x = 2260 px, outside the 1280-px canvas, so it is not visible. | [Code] / [Inferred] |
| D9 | `CLAUDE.md` (workflow): "State clearly which events, guards, or actions are being added or modified in XState." | The project does not use XState (a JavaScript library); state is implicit in GDScript. | [Code] |
| D10 | `CLAUDE.md`: technology stack lists Blender 5.3.0. | No Blender files in the repository (`Blender/` is empty). | [Code] |
| D11 | Provisional name "Nimortal", version 0.1.1 (`appStatus.md`). | `config/name = "nim_v04"`; no `config/version`. | [Code] |
| D12 | `CLAUDE.md`: solver plays randomly in safe positions; theory as described. | Confirmed. | [Code] [Sim] |

## 2. Defects and risks

| # | Severity | Problem | Evidence | Label |
|---|---|---|---|---|
| B1 | High | **Shared vessel material.** All vessel instances share one `StandardMaterial3D` (sub-resource without `resource_local_to_scene`). Highlighting one vessel (`emission_enabled`, colour) changes every vessel; and because the code *inverts* `emission_enabled`, selecting two vessels in a row switches the highlight off again. The solver's red highlight would also apply to all vessels. | `vase.tscn` lines 43–48, 62; `main.gd` 102–104, 154–156, 175–176 | [Code] / [Inferred] — confirm at runtime |
| B2 | High | **Extra vessel node** `vase` in `main.tscn`, outside `symbols`. Clicking it raises a script error (`symbols/vase/...` not found → property access on null). It is also an unexplained visual 9th vessel in code row 2. | `main.tscn` line 191; `main.gd` 99 | [Code] / [Inferred] |
| B3 | High | **Quit in the final scene errors.** The detached main scene still listens to `EventBus.Quit` and calls `get_tree()` outside the tree (null) before the final scene's own handler. Likely cause of the reported crash. | `main.gd` 64, 279–280; `finalScene.gd` 17, 30–31; `sceneManager.gd` | [Inferred] / [Unverified] |
| B4 | Medium | **Scene instances are leaked and stay connected.** `SceneManager` never records the original main scene, creates a second `main` on return, and never frees detached scenes; all of them keep their `EventBus` connections (Reset/Quit run on detached scenes). | `sceneManager.gd` 10–33 | [Code] / [Inferred] |
| B5 | Medium | **Reset during the win sequence does not cancel it.** After a win, input is enabled; if reset is pressed during the camera/Guardian animation, the board resets but `playerWin` still finishes and starts the doors + fade + final scene. Running tweens are never killed. | `main.gd` 200–212, 297–345 | [Inferred] |
| B6 | Medium | **Second visit to the final scene** reuses the old instance: no fade-in, no new timer; the video state depends on `VideoStreamPlayer` autoplay/pause behaviour. | `sceneManager.gd` 36–53; `finalScene.gd` 14–25 | [Inferred] / [Unverified] |
| B7 | Medium | **Guardian expression is not restored** on reset (it keeps the last frame of `playerWin`/`playerLose`); `loseBack`/`winBack` exist but are unused. | `main.gd` `_reset` | [Code] |
| B8 | Medium | **Missing source file** `images/exitActive.png` (quit button pressed texture). Works only thanks to the cached import in `.godot/`; lost on a clean checkout or cache rebuild. | `UI.tscn` line 12 | [Code] |
| B9 | Medium | **Start-up time and mobile performance**: 309 MB of text scenes, multi-million-triangle geometry, 13,600 particles, Mobile renderer, 4× MSAA + FXAA. | document 04 | [Code] / [Inferred] |
| B10 | Medium | **Android quit** with `get_tree().quit()` crashed in the previous app (playbook §3). | `main.gd` 280; `finalScene.gd` 31 | [Inferred] |
| B11 | Low | Board state stored three times (`emitting`, counts, id lists); end of game read from particle flags. Easy to break when the fire effect changes (e.g. shader instead of particles). | `main.gd` | [Code] |
| B12 | Low | `_play()` would loop forever on an empty board; the guard in `_on_timer_play_timeout` is ineffective. Unreachable today. | `main.gd` 166–171, 282–284 | [Code] |
| B13 | Low | `!a == b` relies on Godot 4 precedence (`!` below `==`); correct but easy to misread. | `main.gd` 106, 148 | [Code] / [Inferred] |
| B14 | Low | `timerSymbolsOff` connected and disconnected every turn (comment in Spanish explains the "already connected" error); `CONNECT_ONE_SHOT` would express it directly. | `main.gd` 196, 290 | [Code] |
| B15 | Low | Final scene: black fade rectangle covers only part of the screen; root offsets and `settingButton` positions suggest a former 2560×1440 layout. | `finalScene.tscn`, `UI.tscn` | [Code] / [Inferred] |
| B16 | Low | Video paused at 8 s of 10 s. | `finalScene.tscn` Timer | [Code] |
| B17 | Low | Safe-branch highlight does not set `emission_intensity` (keeps the last value). | `main.gd` 175–176 | [Code] |
| B18 | Low | Dead code and debug output: unused variables, `print("hola ", …)`, `print("Intentando ir a B...")`, commented code. | `main.gd`, `sceneManager.gd`, `nimGuardian.gd` | [Code] |
| B19 | Low | Unused assets (all `.glb`, HDRIs, most texture sets, `buttonBox.tscn`, `finalScene.ogv`, `sourceLight.png`) and orphan `.import` files. | document 01 §6 | [Code] |
| B20 | Low | Result texts not localised; label default text "YOU\nLOST" differs from the code's "YOU \nLOSE". | `UI.tscn`, `main.gd` 205, 209 | [Code] |
| B21 | Low | `.gitignore`/`.gitattributes` exist but the folder is not a Git repository: no version history. | project root | [Code] |

## 3. Runtime verification checklist (not performed)

These checks need the app running (editor or device) and were deliberately not done. Suggested order:

1. Select one vessel, then a second one in the same row: do only the selected vessels glow, or all / none? (B1)
2. Click the vessel in the centre of the third row from the camera. (B2)
3. Win a game, then press quit in the final scene from the editor and from an exported build. (B3)
4. Win, press reset in the final scene, win again: fade-in, timer and video on the second visit. (B4, B6)
5. Press reset while the Guardian's `playerWin` animation is running. (B5)
6. Measure start-up time with and without the Guardian/temple scenes; profile frame time on a mid/low-end phone. (B9)
7. Check how the default light values and the 0.20-nit emission look with physical light units. (document 04 §2)
8. Delete `.godot/` in a **copy** of the project and open it: confirm the missing `exitActive.png`. (B8)

## 4. Open questions for the project owner

1. Is the extra `vase` node in `main.tscn` intentional (decoration) or a leftover?
2. Which counting direction should official documents use for rows (from the camera or from the temple)?
3. Should the delete button keep its current meaning (commit move) — `appStatus.md` describes it differently?
4. Should the random toggle reset the board immediately?
5. In the final scene, should quit leave the app or return to the start screen?
6. Should the result label be visible?
7. Is pausing the 10 s video at 8 s intentional?

## 5. Recommendations (advisory only)

No implementation is authorised by this task. Recommendations are ordered by expected value.

### 5.1 Correctness

1. **Per-vessel highlight state:** make the vessel material local to each instance (`resource_local_to_scene`, or a per-instance `material_override`/`instance uniform` in a shader), and set the highlight from the `selected` flag instead of inverting it. (B1)
2. **Remove or isolate the extra vessel** (or make `_symbolSelected` ignore nodes that are not children of `symbols`). (B2)
3. **Scene management:** either use `get_tree().change_scene_to_packed()`/`change_scene_to_file()` (frees the old scene), or have `SceneManager` register the initial main scene and disconnect `EventBus` signals in `_exit_tree()`. Handle quit in one place only. (B3, B4, B6)
4. **Cancel end-of-game sequences on reset:** keep references to running tweens and kill them; stop the Guardian animation and return it to a neutral pose (`RESET` animation or `loseBack`/`winBack`); ignore `GuardianAnimationFinished` after a reset. (B5, B7)
5. **Single source of truth for the board:** a small pure-GDScript class (e.g. counts + id lists + `nim_sum()`, `is_safe()`, `best_move()`, `random_move()`) used by the scene only for display. It can be unit-tested headless, as the playbook recommends (`app/tests/`). (B11, B12)
6. Restore `images/exitActive.png` from its original location. (B8)

### 5.2 Performance and mobile readiness

1. Investigate the start-up cost first: compare loading `main.tscn` with the Guardian/temple removed; consider binary `.scn`/`.res` resources or referencing the imported `.glb` scenes instead of text-embedded meshes; consider threaded loading with a loading screen. (B9)
2. Reduce polygon counts (decimate in Blender, or use Godot's mesh LOD), especially the vessel (×35) and the Guardian. (B9)
3. Evaluate the shader-based fire mentioned in `appStatus.md` instead of `GPUParticles3D`, or reduce particle counts. (B9)
4. Decide the renderer for Android (playbook: `gl_compatibility`), then tune MSAA/FXAA/anisotropy and shadows for it. (B9)
5. Apply the playbook's Android quit approach and start the export set-up (package name, debug preset, Gradle template) early. (B10)

### 5.3 Maintainability

1. Put the project under Git (the ignore files are already there) before any refactor. (B21)
2. Move unused assets out of `res://` (or add `.gdignore` to an archive folder) to shorten imports and exports; delete orphan `.import` files only after confirming the sources are not needed. (B19)
3. Record `config/version` and the final application name in `project.godot`. (D11)
4. Make the game state explicit (an `enum` or a small state machine) instead of relying on input locking and timers. (§7 of document 02)
5. Replace debug `print`s with a debug flag; remove dead code. (B18)
6. Add localisation (EN/ES) for every user-visible text. (B20)
7. Update `appStatus.md`/`CLAUDE.md` descriptions where they differ from the code (D1–D9), once the owner decides which behaviour is correct.

### 5.4 Game design options (for the owner's consideration)

- Randomise the solver's choice among the winning rows and among the vessels of a row, so its play looks less mechanical (it stays optimal).
- Difficulty levels: e.g. the solver plays the optimal move only with probability *p*.
- Let the player choose who starts; show the nim-sum or a hint as a learning aid.
