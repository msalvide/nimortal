# 05 — Issues, discrepancies and recommendations

Language: **English** · [Español](../es/05_issues_and_recommendations.md) · [Index](README.md)

Severity scale: **High** = wrong behaviour or crash in normal use; **Medium** = wrong behaviour in some situations, or a serious risk for the mobile release; **Low** = cleanliness, maintainability, minor visual issue.

Status on 2026-12-17. The owner's answers of 2026-12-08 are in `05_issues_and_recommendations_response.md` (repository root); the tasks that fixed each item are in `TASKS.md`.

## 1. Discrepancies between the preliminary documents and the implementation

| # | Source statement (2026-12-05) | Implementation / resolution | Status |
|---|---|---|---|
| D1 | `CLAUDE.md`: rows have capacities 9, 8, 9, 8. | `vasesMaxByRow = [8, 9, 8, 9]` indexed from the temple = 9, 8, 9, 8 from the camera. Owner (2026-12-08): rows are counted from the camera; stated in `CLAUDE.md` (Task 11). The extra vessel was removed. | Resolved |
| D2 | `CLAUDE.md`: default board 7, 6, 3, 2 active. | `[2, 3, 6, 7]` in code order = 7, 6, 3, 2 from the camera; safe. | Confirmed |
| D3 | `appStatus.md`: `deleteButton` "deselects all currently selected vessels". | It **puts out** the selected vessels (commits the move); owner confirmed. Corrected in the `appStatus.md` entry of 2026-12-17. | Resolved |
| D4 | `appStatus.md`: `randomButton` resets the board with a random configuration. | It is a toggle applied at the next reset; owner keeps it so. Corrected in `appStatus.md`. | Resolved |
| D5 | `appStatus.md`: in `finalScene`, `quitButton` returns to the start screen. | Owner (2026-12-08): quit leaves the app, reset returns to the game; implemented in Task 3. | Resolved |
| D6 | `appStatus.md`: outcome labels are invisible. | The owner commented out the lines that showed them; they may be replaced later. | Resolved |
| D7 | `appStatus.md`: the app changes scene according to the outcome. | Only a win changes scene; a loss stays on the Guardian until reset. Owner confirmed; corrected in `appStatus.md`. | Resolved |
| D8 | `appStatus.md`: `settingButton` non-functional. | Task 18: visible in the bottom-right corner. Task 19: window with tabs Settings (language) and Help (placeholder). Task 20: Help pages done. Task 21: Music and Sounds sliders. | Owner's content list (2026-12-19): language, Help pages, music and sounds: all done |
| D9 | `CLAUDE.md`: "…in XState." | Belonged to another project (owner); line removed from `CLAUDE.md` (Task 11). | Resolved |
| D10 | Blender 5.3.0 in the stack, no `.blend` files. | `Blender/` now holds the sources and tools. | Resolved |
| D11 | Name "Nimortal", version 0.1.1. | `config/name = "Nimortal"`, `config/version = "0.9.0"` (Task 25). | Fixed |
| D12 | Solver plays randomly in safe positions. | Confirmed. | Confirmed |

## 2. Defects and risks

| # | Severity | Problem | Status (2026-12-17) | Label |
|---|---|---|---|---|
| B1 | High | All vessels shared one material: highlighting one changed every vessel. | **Fixed** by the owner (material local to scene); highlight is now an outline per vessel. The fire material had the same problem and was fixed in Task 6. | [Test] |
| B2 | High | Extra vessel node outside `symbols` (script error on click). | **Fixed** by the owner (removed). | [Code] |
| B3 | High | Quit in the final scene errored (detached main scene still connected). | **Fixed** (Task 3): scenes freed on change; single quit in `SceneManager`. | [Test] |
| B4 | Medium | Scene instances leaked and stayed connected to `EventBus`. | **Fixed** (Task 3): `change_scene_to_packed()`. | [Test] |
| B5 | Medium | Reset during the end-of-game sequence did not cancel it (tweens and their callbacks kept running). | **Fixed** (Task 12, 2026-12-17): input stays locked from the winning move until the final scene, and from the solver’s last move until `playerLose` ends (owner’s decisions 2026-12-08 and 2026-12-17); checked by the owner in the editor. | [Test] |
| B6 | Medium | Second visit to the final scene reused the old instance (no fade-in, no timer). | **Fixed** (Task 3). | [Test] |
| B7 | Medium | Guardian expression not restored on reset. | **Fixed**: `_reset()` stops the `AnimationPlayer`; frame 0 is the neutral face (verified after and during an animation, Task 9). Since Task 12 no reset is possible before the animation has ended. | [Test] |
| B8 | Medium | Missing source file `images/exitActive.png`. | **Fixed** by the owner (`exitNormal`/`exitPressed`/`exitDisabled`). | [Code] |
| B9 | Medium | Start-up time and mobile performance. | **Fixed** (Tasks 4–10 and the owner's redesign): A11 60 fps, cold start ≈ 5.4 s; debug APK 78 MB, 57 MB since Task 13. | [Test] |
| B10 | Medium | Android quit with `get_tree().quit()` crashed in the previous app. | **Fixed** (Task 3), verified on the A11 (Task 4): quit and Back send the app to the background. | [Test] |
| B11 | Low | Board state stored three times; end of game read from the fire. | **Partly**: since Task 6 the fire is behind the vessel API (`set_lit`/`is_lit`); the triple storage remains. | [Code] |
| B12 | Low | `_play()` would loop forever on an empty board; ineffective guard (line 300). | **Fixed** (Task 14): the guard checks the board counts; test `test_empty_board_gives_no_move`. | [Test] |
| B13 | Low | `!a == b` relies on Godot 4 precedence. | **Fixed** (Task 14): `isymbol != ind`. | [Code] |
| B14 | Low | `timerSymbolsOff` connected and disconnected every turn. | **Fixed** (Task 14): one-shot connection (`CONNECT_ONE_SHOT`), no manual disconnect. | [Code] |
| B15 | Low | Final scene: fade rectangle covered part of the screen; offsets from an old 2560×1440 layout; `settingButton` off-canvas; final-scene reset button not centred. | **Fixed** (Task 13): full-screen fade and video, reset button anchored bottom-centre; `settingButton` see D8. Checked by the owner in the editor and on the A11. | [Test] |
| B16 | Low | Video paused at 8 s of 10 s. | **Not a defect**: intentional (owner). No longer applies: the video was replaced in Task 24. | [Code] |
| B17 | Low | Safe-branch highlight intensity. | **Fixed** (Task 6); highlights are now outlines with one red. | [Code] |
| B18 | Low | Dead code and debug output. | **Fixed** (Tasks 10 and 14): unused variables, the unused handler `_randomButton`, all `print`s and the commented-out code in `main.gd` and `quadMeshShader.gdshader` removed. Left: `quitButton` and two locals in `_addVases`, harmless. | [Code] |
| B19 | Low | Unused assets and orphan `.import` files. | **Fixed** (owner's redesign, Task 10). | [Code] |
| B20 | Low | Result texts not localised. | Deferred: the label is hidden and may be removed (owner). | [Code] |
| B21 | Low | No version control. | **Fixed** (Task 2): Git + LFS, private GitHub repository. | [Code] |
| B22 | Medium | On a win the end sequence started while the last fires were still going out. | **Fixed** (Task 8): `vase.gd` emits `fire_out`; `main.gd` waits for it. | [Test] |
| B23 | Medium | Final-scene quit button had lost its images. | **Fixed** (Task 3). | [Test] |
| B24 | Medium | Shader flame turned with the vessel's random rotation. | **Fixed** (Task 6): Y-axis billboard. | [Test] |
| B25 | Low | Black bars at the sides on wide phone screens (16:9 game, stretch aspect `keep`, A11 is 19.5:9). | **Fixed** (Task 13): aspect `expand`, anchored UI, mountain backdrop 1.35× wider, final video covers the screen. Checked by the owner on the A11. | [Test] |
| B26 | Low | UI images are 2048 × 2048 (30 MB in total) for buttons drawn at ≈ 75 px: APK size and memory. | **Fixed** (Task 13): imported with `size_limit = 256`, sources unchanged; debug APK 78 → 57 MB. | [Test] |
| B27 | High | After the redesign the win sequence stopped after the Guardian's animation (lost script connection; old temple door paths). | **Fixed** (Task 8): `main.gd` listens to the Guardian's `AnimationPlayer`; door paths updated. | [Test] |
| B28 | Low | Updating `guardian.tscn` from a new `.glb` is a manual step (copy mesh and animations, restore UIDs, rename animations). | Open; see 5.3. | [Code] |
| B29 | Low | `.gitattributes` still sends `guardian.tscn` (now 8.3 MB) and the deleted `pilono.tscn` to LFS "until B9". | Open; optional clean-up. | [Code] |

## 3. Runtime verification

The checklist of 2026-12-05 has been run, except where stated: [Test]

| Check | Result |
|---|---|
| Selection of two vessels in a row (B1) | Only the selected vessels are outlined (owner, editor). |
| Extra vessel (B2) | Removed. |
| Quit in the final scene, editor and phone (B3, B10) | Works; on Android the app goes to the background. |
| Win → reset in the final scene → win again (B4, B6) | Fade-in, timer and video work on the second visit. |
| Reset during the end-of-game sequence (B5) | Impossible since Task 12: buttons do nothing during the animations (owner, editor, 2026-12-17); input enabled again at the right moment (headless). |
| Start-up and frame rate on a low-end phone (B9) | Measured on the A11 (document 04 §9). |
| Light values with physical units | No longer relevant: no lights. |
| Open a clean copy without `.godot/` (B8) | **Not done** [Unverified]; the Task 2 clone check compared files only. |
| Guardian expressions after the low-poly conversion | Owner: "looks perfect" (Task 9). |
| Win sequence after the redesign | Guardian → doors → final scene → reset (headless and owner, Task 8). |

## 4. Questions for the project owner

Answered on 2026-12-08 (`05_issues_and_recommendations_response.md`):

| # | Question | Answer |
|---|---|---|
| 1 | Is the extra `vase` node intentional? | No, it was a test; removed. |
| 2 | Counting direction for rows? | From the camera. |
| 3 | Meaning of the delete button? | It removes (puts out) the vessels. |
| 4 | Should the random toggle reset at once? | No, keep the toggle. |
| 5 | Quit in the final scene? | Quit leaves the app; reset returns to the start. |
| 6 | Should the result label be visible? | No; it will be replaced or removed later. |
| 7 | Is pausing the video at 8 s intentional? | Yes; the video was a temporary solution, replaced by the 3D final scene on 2026-12-25 (Task 24). |

Still open:

1. (Answered 2026-12-29: store build in progress, Task 25.) Should a purchase to remove the ads be offered? To decide after launch.

## 5. Recommendations (advisory only)

Nothing here is authorised until the owner chooses it as a task.

### 5.1 Correctness

1. **Done (Task 12):** end-of-game sequence locked against reset (B5).
2. **Single source of truth for the board (B11):** a small pure-GDScript class (counts + id lists + `nim_sum()`, `best_move()`, `random_move()`), used by the scene only for display, with unit tests next to the project tests in `app/tests/`. Not done: the owner chose no refactor in Task 14 (2026-12-17).
3. **Done (Task 14):** small fixes B12, B13, B14, B18.

### 5.2 Mobile and release

1. **Done (Task 13):** UI task — wide screens, image size, final-scene layout (B15, B25, B26); `settingButton` hidden (D8).
2. **Store build:** bundle, listing and privacy policy done (Task 25). Remaining: rest of the console forms, internal test, closed test (12 testers, 14 days), ads (Task 26), production as 1.0.0.
3. Keep the perf probe as the acceptance gate for every new asset (document 06).
4. **Done (Task 15):** fire fade look (faster, random soft patches) and conical flame.

### 5.3 Maintainability

1. **Done (Task 14):** project tests in `app/tests/` (26 tests since Task 21, one runner; document 04 §12). Run them before every release (playbook §8).
2. Make the Guardian import repeatable (B28): a small headless Godot script in the project that copies mesh and animations from `nimGuardian.glb` into `guardian.tscn`, or an inherited scene from the `.glb`.
3. Clean the LFS rules (B29) at a convenient moment.
4. Add localisation (EN/ES) when user-visible texts are added (playbook §8).
5. Make the game state explicit (an `enum` or a small state machine) instead of relying on input locking and timers (document 02 §7).

### 5.4 Game design options (for the owner's consideration)

- Randomise the solver's choice among the winning rows and among the vessels of a row, so its play looks less mechanical (it stays optimal).
- Difficulty levels: e.g. the solver plays the optimal move only with probability *p*.
- Let the player choose who starts; show the nim-sum or a hint as a learning aid.
