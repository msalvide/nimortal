# Ongoing conversation — Nim ("Nimortal")

Running log of our working sessions: one `### date` section per day, with the open items and a resume point when we pause. Entries are added and never deleted.

---

### 2026-12-05

**Done**
- Task 1 (analysis and bilingual technical documentation) completed. Documentation is in `docs/en/` and `docs/es/` (README + 01–05).
  - Task 1 was read-only. A SHA-256 check of all 1,716 project files gave the same result before and after.
  - Godot and Blender were not opened. Runtime behaviour was not observed; the runtime checklist is in `docs/*/05` §3.
  - The solver was checked by simulation on all 8,100 boards: no failures. The default board (2, 3, 6, 7) is safe, so the player cannot win it.
- Main findings (details in `docs/*/05`):
  - B1: all vessels share one material, so highlights probably affect every vessel.
  - B2: an extra `vase` node in `main.tscn` gives a script error when clicked.
  - B3/B4: `SceneManager` keeps detached scenes connected to `EventBus`. This is the probable cause of the quit crash in `finalScene`.
  - B9: slow start, probably from ≈ 309 MB of text scenes and high polygon counts.
  - D3–D7: `appStatus.md` differs from the code (delete button, random button, quit in final scene, result label, scene change on loss).
- Rough estimate given: 6–10 weeks to publication (4–6 weeks for a smaller first version). Art and audio, and the first phone performance test, are the main variables.

**Information from the user (2026-12-05)**
- Google Play Console and AdMob accounts already exist, are approved and work. *Join the Points!* is live with ads: https://play.google.com/store/apps/details?id=com.msalvide.jointhepoints&hl=en_US
  - Consequence: the 7-day AdMob account review is not needed. Still needed per app: an AdMob app review after linking the store listing (≈ 1 day last time), and the Play closed test / production reviews.
- The 12-testers × 14-days requirement was met for the previous app with the free app "Fourteen" (testers test each other's apps): https://play.google.com/store/apps/details?id=app.getfourteen&pli=1. Plan to use it again.
  - The playbook says the requirement is probably per app: check on day 1 by creating the new app as a draft in Play Console.
- Effect on the estimate: about one week less of waiting. The 14-day closed test remains the main wait and can overlap with the development work.
- Goal: an app that can be published and monetized.

**Decisions**
- 2026-12-05 (user): keep this file (`ongoing_conversation.md`) in the project root, with a dated entry for each session.

**Open items**
1. User decision: update `TASKS.md` with Task 1 as "Completed [x] (2026-12-05, v0.1.1)" (the proposed text is in the chat of 2026-12-05).
2. User answers to the 7 open questions in `docs/*/05` §4:
   - Is the extra `vase` node intentional?
   - Which direction do rows count from?
   - What should the delete button mean?
   - Should the random button reset the board immediately?
   - In the final scene, should quit exit the app or return to the start?
   - Should the result label be visible?
   - Is pausing the 10 s video at 8 s intentional?
3. User feedback on the documentation.
4. Plan the first development tasks. Proposal: phase 1 fixes (B1, B2, B3/B4, B5/B7, B8, git repository), one task at a time in `TASKS.md`.

**Resume point**
Next session:
1. Read this file.
2. Get the user's decisions on open items 1 and 2, and their feedback on the docs.
3. Propose the first development task with options and a recommendation.

---

### 2026-12-08

**Done**
- Read `ongoing_conversation.md`, `docs/en/05_issues_and_recommendations.md` and the user's answers in `05_issues_and_recommendations_response.md`.
- Spot-checked the user's reported fixes (read-only, files only, Godot not opened):
  - Verified: `config/name="Nimortal"`; `resource_local_to_scene = true` present in `vase.tscn` and `vase_alternative.tscn` (B1); no reference to `exitActive` left, `exitNormal/Pressed/Disabled.png` exist (B8); `resultLabel.visible = true` lines commented out (D6); `Blender/Nimortal.blend` present (D10); `vase_alternative.tscn` exists (B9 shader alternative).
  - Not verified: B1 and B2 at runtime; that no extra `vase` node remains anywhere in `main.tscn` (only a simple pattern check).
  - Still true: no `config/version`; renderer `mobile`; folder is not a Git repository (B21).

**Decisions (user, recorded 2026-12-08, from `05_issues_and_recommendations_response.md`)**
- Rows are counted from the camera toward the temple.
- `deleteButton` extinguishes the selected vessels (commits the move); selection/deselection is by clicking a vessel.
- `randomButton` stays a toggle; it takes effect on the next reset.
- Final scene: `quitButton` exits the app; `resetButton` returns to the initial screen.
- `resultLabel` stays hidden; labels will be modified or removed later.
- Pausing the video at 8 s is intentional; the video is a provisional final scene.
- The extra `vase` was for position/scale testing; removed.
- D9 (XState line in `CLAUDE.md`) belongs to another project.

**Open items**
1. Choose Task 2 (options proposed in chat on 2026-12-08).
2. Still pending from 2026-12-05: mark Task 1 as completed in `TASKS.md`.
3. Update `appStatus.md` / `CLAUDE.md` with the decisions above (D3–D9) — to schedule as a task.

**Resume point**
Define Task 2 with the user and add it to `TASKS.md`.

**Update (2026-12-08, later)**
- Decision (user): Task 2 = option A (Git + GitHub). Task 1 marked "Completed [x] (2026-12-05, v0.1.1)" in `TASKS.md`; Task 2 added as "In progress".
- Found: `gh` not installed; no project in `apps_projects/` is under Git yet; `guardian.tscn` (227 MB) and `Nimortal.blend`/`.blend1` (136 MB each) exceed GitHub's 100 MB per-file limit.
- Open: user's GitHub preparation steps; GitHub structure (one repo per app vs organization); large-file handling; repo root.

**Update (2026-12-08, Task 2 progress)**
- Decisions (user): one private repo per app under the personal account; LFS for binaries; repo root `Nim/`; noreply commit address.
- Done: root `.gitattributes`/`.gitignore`; `git init`; first commit (203 files, 82 in LFS ≈ 745 MB). Verified: no `.godot/` or `*.blend1` files tracked; no non-LFS file above 50 MB.
- Next: user creates empty private repo `nimortal` on GitHub; then push (browser sign-in by the user), clone-check.

**Update (2026-12-08, push)**
- First push failed (no stored login; background run cannot open the sign-in window). User ran `git credential-manager github login`; account `msalvide` stored.
- Pushed to private `https://github.com/msalvide/nimortal` (72 LFS objects, 724 MB).
- Verified by fresh clone: 203 files; identical except line endings (CRLF→LF) in `appStatus.md` and `05_issues_and_recommendations_response.md`.
- Open: last Task 2 step (where to document the Git workflow), then close Task 2.

**Update (2026-12-08, Task 2 closed)**
- Decision (user): Git workflow documented as A + C → `GODOT_ANDROID_PLAYBOOK.md` §9 and a "Version control" section in `CLAUDE.md`.
- Task 2 marked "Completed [x] (2026-12-08, v0.1.1)" in `TASKS.md`.

**Open items**
1. Choose Task 3. Proposed order (2026-12-08): B (scene management + quit: B3, B4, B6, B10), then D (first phone test: B9), C (reset cancels end sequence: B5, B7), E (update `appStatus.md`/`CLAUDE.md` with D3–D9 decisions, incl. removing the XState line).

**Resume point**
Next session: read this file and `TASKS.md`; define Task 3 with the user.

**Update (2026-12-08, Task 3 started)**
- Task 3 = scene management and quitting (B3, B4, B6, B10). Decisions recorded in `TASKS.md`: `change_scene_to_packed()` with both scenes cached in `SceneManager` (gate: fall back to keeping the instance alive if the return is still slow); single `quit_app()` (Android `moveTaskToBack`); Back = quit; `quit_on_go_back=false`; user runs the editor tests; debug build on a phone as soon as possible.
- Code written (not run, not committed yet): `sceneManager.gd` rewritten, quit handlers removed from `main.gd`/`finalScene.gd`, `project.godot` setting. Temporary timing prints added.
- Resume point: user runs the checklist in the editor and sends the Output log; then commit, push, remove timing prints once the gate is decided.

**Update (2026-12-08, Task 3 test results — `app_start.txt`)**
- Passed: quit in game, final scene video, reset from final scene, second win (B6), lose + reset. Return to the game: 29 ms → option A kept.
- Start-up on PC (GTX 1080): first frame at **29 s**; the main scene load is ≈ 21 s of it (B9). Critical for the phone.
- Found and fixed: B23 final-scene quit button pointed to deleted `quit*.png` images. Needs re-test.
- New findings (not fixed): B22 on a player win the camera moves before the last fires go out (the solver path waits `timerSymbolsOff` 1.3 s); reset button in the final scene not horizontally centred; "invalid UID" warnings in `UI.tscn`/`UI_finalScene.tscn` (UIDs differ from the `.import` files; harmless, editor re-save fixes); GDScript unused-variable warnings (B18).

**Update (2026-12-08, Task 3 closed)**
- User re-test: quit in the final scene works (B3 fixed). Decisions: B22 → Task C; reset-button centring → later UI task; next task = debug build on a phone.
- Timing prints removed. Task 3 "Completed [x] (2026-12-08, v0.1.1)". `app_start.txt` (user's Output log) left untracked in the root.

**Open items**
1. Define Task 4: Android debug build on a phone (export setup, start-up measurement, Back/quit check, particle vs shader fire).
2. Later: Task C (B5, B7, B22), UI task (reset centring, `settingButton`, B15), docs update (D3–D9), B9 start-up (29 s on PC).

**Resume point**
Define Task 4 with the user.

**Update (2026-12-08, Task 4 — fire test on the Galaxy A11)**
- A11 runs 32-bit Android (`armeabi-v7a` only) although its CPU is 64-bit: first install failed (`INSTALL_FAILED_NO_MATCHING_ABIS`); presets switched to armeabi-v7a.
- Mobile renderer runs on the A11 (Vulkan 1.1.128, Adreno 506; warning "vulkan hardware level does not meet the minimum requirement" and one `R8_Uint` storage-image error), no fallback.
- Fire test, 34 vessels, average fps (worst frame):

| Mode | Mobile (Vulkan) | Compatibility (GLES 3.2) |
|---|---|---|
| Empty scene (3 lights, shadows) | 39.9 (26 ms) | 60.0 (17 ms) |
| Vessels, no fire | 17.0 (59 ms) | 37.3 (27 ms) |
| Shader fire | 13.3 (76 ms) | 28.9 (35 ms) |
| Particle fire | 9.6 (105 ms) | 7.5 (142 ms) |

- Reading: Compatibility is 2× faster everywhere except particles; particle fire unusable on this phone in both renderers; shader fire costs ≈ 8 fps over the bare vessels in Compatibility; the vessels alone cost ≈ 23 fps (mesh/material, 34 copies). Fire-test start-up ≈ 4–6 s.
- Compatibility logs "Screen space AA is currently unavailable" (FXAA setting `screen_space_aa=1` ignored there).
- Fire-test export needed `vase.tscn`/`vase_alternative.tscn` listed explicitly (script `preload`s are not followed by the "selected scenes" filter); the missing `SceneManager` autoload errors in that build are expected.
- Next: full game builds (exporting), start-up and fps of the real game, quit/Back check; user judges fire visuals.

**Update (2026-12-08, Task 4 — full game on the Galaxy A11)**
- Debug APK size 481 MB (all resources, incl. unused `.glb`, HDRIs; B19). Export 70–100 s; install 28 s.
- Cold start (logcat `Start proc` → `main._ready` "reset"): Compatibility **9.2 s**, Mobile **16.8 s**. (PC editor run was 29 s: the export converts text scenes to binary.)
- Frame rate (`--print-fps` passed as intent extra `command_line_params`): Compatibility **2–3 fps**, Mobile **1–2 fps**. Unplayable; the full scene (temple, mountain, Guardian, 3 shadowed lights, 34 vessels with particle fire) is far beyond this phone.
- B10 verified on device: quit button and Android Back → `moveTaskToBack`, process stays alive, no crash.
- Compatibility build left installed for the user to see.

**Update (2026-12-08, Task 4 closed)**
- Decisions (user): renderer = Compatibility; particle fire rejected, shader fire is the way forward; next task = frame rate on phones (B9).
- User saw the shader fire rotated on some vessels → B24: billboard in `quadMeshShader.gdshader` applied before the model transform, so the vessel's random rotation reaches the flame.
- Measured scene weight: ≈ 3.5 M triangles (Guardian 1.81 M, temple 1.32 M, mountain 0.26 M, vessels 0.15 M), plus 2 shadow-casting lights.
- User question: why is a static scene so heavy, when action games run well? Answered in chat (triangle budget, shadow passes, per-pixel cost; static scenes suit baking).

**Open items**
1. Define Task 5 (frame rate, B9) with the user.
2. Later: B24 (billboard) with the shader-fire integration; Task C (B5, B7, B22); UI task; docs update; playbook lessons from Task 4.

**Resume point**
Define Task 5.

**Update (2026-12-08, Task 5 closed, Task 6 defined)**
- Perf probe on the A11: cost is per pixel (lights, shadows, large surfaces, particles), not per triangle. Table in `TASKS.md` Task 5.
- Decision (user): low-poly redesign of the visuals (user models in Blender) following `docs/en/06_art_budget.md`; next task = shader fire in the game + B24.
- Added: `docs/en/06_art_budget.md` (English only), playbook §10 (lessons of Tasks 4–5).
- Task 6 drafted; decisions pending (vessel files, preview camera/light, billboard type, scale).

**Update (2026-12-08, Task 6 closed)**
- Shader fire in the game, B24 fixed; shared-material bug found by the user and fixed; checked on PC (user) and on the A11 (screenshot by `adb exec-out screencap`).
- Decisions (user): solver's red always the same intensity (done, also B17); fade "too vertical and a bit slow" → later: faster fade + random mask in the shader; reset during the win sequence → UI disabled until the final scene (Task C).
- Found: black bars left/right on the phone (16:9 game on 19.5:9 screen) → UI task.

**Open items**
1. Next (proposed): make Compatibility the project's default renderer (small), then Task C (B5 with the user's decision, B7, B22).
2. Later: fire fade look; UI task (black bars, reset centring, `settingButton`, B15); docs update (D3–D9); art redesign (user, `docs/en/06_art_budget.md`).

**Resume point**
Confirm the next task with the user.

**Update (2026-12-08, pause)**
- Task 7 (Compatibility as default renderer) defined in `TASKS.md`, **not applied**: the Godot editor was open (it can overwrite `project.godot`). No project file changed for Task 7.
- The user starts the low-poly redesign in Blender (`docs/en/06_art_budget.md`).
- User question: the temple's inscriptions were made with the Multires modifier (relief look) and exported to `.glb`; is that what makes it heavy? How to see a mesh's topology in Godot? Answered in chat: yes, the exported Multires level is the probable cause of the temple's ≈ 1.3 M triangles; bake the relief into the low-poly's texture (colour with the shading baked in, or a normal map only on the inscription panels); Godot wireframe: 3D viewport menu "Perspective" → Display Wireframe; triangle counts: Blender Statistics overlay, or Godot Debugger → Monitors → "Total Primitives" while the game runs.

**Open items**
1. Task 7: close the editor, apply, export, check on the A11, user checks the PC editor.
2. Task C (B5 with the user's decision: UI disabled from a win until the final scene; B7; B22).
3. Later: fire fade look (faster + random mask); UI task (black bars, reset centring, `settingButton`, B15); docs update (D3–D9, incl. the XState line in `CLAUDE.md`); `appStatus.md` entry for the changes of 2026-12-08.
4. User: art redesign in Blender; each new asset checked with the perf probe (≥ 45 fps on the A11).

**Resume point**
When the user returns with art updates: read this file and `TASKS.md`; first apply Task 7 (editor must be closed), then integrate/measure the new assets, then Task C.

---

### 2026-12-17

**Done**
- Task 7 changes applied to `project.godot` and `export_presets.cfg` (Godot editor closed at that moment). Export and phone check pending.
- Review of the user's redesign (files only, not run): no lights, all materials unshaded with baked textures; ≈ 195 k triangles in the scene (was ≈ 3.5 M); Guardian head ≈ 144 k triangles with 52 shape keys (budget 10–20 k); `guardian.tscn` 116 MB text; no missing `res://` references; unused files (`nimGuardian.glb` 92 MB, other `.glb`, 4 `.exr` 33 MB, `finalScene.ogv`, `texture_UV_transform.gdshader`, `sourceLight.png`, `floor.glb`); perf probe outdated; dead code in `main.gd`.
- Win bug analysed (Task 8): Guardian scene lost its script/signal (user restored it, option B); `main.gd` still uses the old `pilonoTemple` door nodes.

**Decisions (user, 2026-12-17)**
- Guardian wiring: option B done by the user; Claude may switch to A if better.
- Blender "win"/"lose" = Godot `playerLose`/`playerWin`, intentional.
- Tasks: 8 win bug, 9 clean-up, 10 documentation.

**Open items**
1. Task 7: user closes the Godot editor and allows USB debugging on the A11 (shown `unauthorized`); then export and check.
2. Task 8: fix door paths in `main.gd`; Guardian wiring A or B.

**Update (2026-12-17, Task 7 on the A11, Task 8 code)**
- Task 7 exported and checked on the A11: Compatibility (OpenGL ES 3.2, Adreno 506), no AA message; redesigned scene at 60 fps (V-Sync cap; was 2–3), cold start 8.3 s, debug APK 244 MB. Commit `c2091a5` (not pushed). A staged deletion of `nimGuardian.gd` slipped into that commit by mistake; fixed forward with `6d039d4` (no history rewrite).
- Task 8 (option A, user 2026-12-17): `main.gd` listens to the Guardian's AnimationPlayer; script/connection removed from `guardian.tscn`; `nimGuardian.gd` and `EventBus.GuardianAnimationFinished` deleted; door paths fixed. Headless check: win → doors open → final scene → reset → main, no errors. Look not checked.

**Open items**
1. User: open the editor (now Compatibility), win a game, check doors/camera/final scene and reset (Task 7 PC check + Task 8 test).
2. User decision: how to commit the redesign (art files, scenes, user's `main.gd`/`vase.gd` changes) together with Task 8.
3. Then Task 9 (clean-up), Task 10 (documentation).

**Update (2026-12-17, Tasks 8 closed, Task 9)**
- Task 8 closed: user checked the win sequence, entry light (user fix, `9d6d901`) and B22 (`0d15d9d`); pushed.
- Task 9 (Guardian low-poly): 20 k triangles / 20 shape keys via `Blender/tools/decimate_guardian.py`; `guardian.tscn` 116 → 8.3 MB; A11: APK 93 MB, cold start 5.5 s, 60 fps in the main view. Commit `289ec40` (not pushed).

**Open items**
1. User: check the new Guardian in the editor (expressions, head rotation, texture).
2. Then Task 10 (clean-up), Task 11 (documentation EN/ES + `appStatus.md`), Task C (B5, B7).

**Update (2026-12-17, Task 9 closed)**
- First low-poly export lost the expressions (bugs in Claude's tools); fixed with the original animations restored and the tools corrected (`11a895c`). User: "looks perfect". Task 9 closed and pushed.

**Open items**
1. Task 10: clean-up (unused files, dead code in `main.gd`, perf probe).
2. Task 11: documentation (EN/ES docs, `appStatus.md`, `CLAUDE.md` D3–D9 incl. the XState line).
3. Later: Task C (B5, B7), fire fade look, UI task (black bars, reset centring, `settingButton`, B15); fps during the Guardian close-up on the A11.

**Resume point**
Define Task 10 with the user (scope proposed in chat 2026-12-17).

**Update (2026-12-17, Task 10 closed, Task 11)**
- Task 10 closed: user played a game in the editor, no errors. Pushed (`b54c8a7`, `08e2d96` local).
- Task 11 (user: Spanish docs = full mirror): `docs/en` and `docs/es` 01–06 + README rewritten for the current state; `appStatus.md` entry 17/12/2026; `CLAUDE.md` (rows from the camera, XState line removed); playbook §11.
- Small correction found while documenting: `msaa_3d = 2` means 4× MSAA (Task 7 notes say 2×).

**Open items**
1. User: review the documentation (EN/ES), `appStatus.md` entry, `CLAUDE.md` changes, playbook §11.
2. Then: push; next task to choose (Task C: B5 reset during the end sequence; UI task: B15, B25, B26, D8; fire fade look; store build).

**Resume point**
Task 11 closed and pushed (2026-12-17).

**Update (2026-12-17, Task 12 = Task C)**
- B5 fixed: input locked during the end sequence (win: until the final scene; loss: until `playerLose` ends; user's choice for the loss path). `SceneManager._change_to()` enables input before every scene change. Headless checks passed; user checked in the editor. Docs 02/03/05 (EN/ES) and `appStatus.md` updated.

**Open items**
1. Next task to choose: UI task (B15, B25 black bars, B26 2048² UI images, D8 settings), fire fade look, store build, small code clean-ups (B12–B14, B18), project tests in `app/tests/`.

**Resume point**
Task 12 closed and pushed (2026-12-17).

**Update (2026-12-17, Task 13 = UI task)**
- User decisions: fill wide screens (aspect `expand`); images imported at 256 px; `settingButton` kept hidden until settings exist; button gap 20 px; vessel scale 0.9. User raised the vessel heights in `main.gd`.
- Result: no bars on the A11, final scene fixed, debug APK 78 → 57 MB. Checked by the user in the editor and on the A11. Docs EN/ES, `appStatus.md` updated.
- Not committed (user's own work in progress): `app/textures/templeMaterial.png`, `Blender/Nimortal.blend` (temple texture).

**Open items**
1. Next task to choose: fire fade look, store build, small code clean-ups (B12–B14, B18), project tests in `app/tests/`, settings screen (D8).
2. Temple texture: user's change; commit when the user says it is ready.

**Resume point**
Task 13 closed and pushed (2026-12-17).

**Update (2026-12-17, Task 14 = clean-up and tests)**
- User decisions: fixes + tests, no board refactor (B11 stays); plain scripts + runner, no add-on; debug prints removed.
- Result: B12, B13, B14, B18 fixed; 12 project tests, `<godot> --headless --path app -s res://tests/run_tests.gd`, all pass (41 s), mutation-checked. User checked in the editor. Docs EN/ES, playbook §11, `appStatus.md` updated.

**Open items**
1. Next task to choose: fire fade look, store build, settings screen (D8), Guardian import tool (B28), LFS rules clean-up (B29).
2. Cold-start measurement lost its end marker (the "reset" print, removed in Task 14): choose a new marker before the next measurement.
3. Temple texture (user's work, uncommitted): commit when the user says it is ready.

**Resume point**
Task 14 closed and pushed (2026-12-17).

**Update (2026-12-17, Task 15 = fire look)**
- User decisions: cone 1.3/0.6, fade style F (random 0.5, softness 0.3, scale 1.5), fade 1.0 s; reopening after Exit/Back always starts a fresh game (found by the user on the A11).
- Result: checked by the user in the editor and on the A11; 12 tests pass. Docs EN/ES, `appStatus.md` updated.

**Open items**
1. Next task to choose: store build, settings screen (D8), Guardian import tool (B28), LFS rules clean-up (B29).
2. Cold-start measurement needs a new end marker.
3. Temple texture (user's work, uncommitted): commit when the user says it is ready.

**Resume point (superseded)**
Task 15 closed and pushed.

**Update (2026-12-17, Task 16 = visual redesign, proof of concept)**
- Target: `appVisualTarget.png` (repo root, untracked: user's file). Temple carved into a sandstone cliff, warm low sun.
- `Blender/tools/build_carved_poc.py` builds `Blender/NimortalCarved.blend` (Nimortal.blend untouched). Modes: full build (overwrites the file), `--cliff-only`, `--temple-only` (replace only those parts). Optional last argument: folder for two preview renders (game camera, wide). Layout taken from the game (`main.tscn`), not from Nimortal.blend.
- Done: cliff (vertical buttresses, gullies), cliff material (grain, stains, dark crevices), temple pass in the script (gate frame, stepped cornices, v2 material, UVs).
- User edits in the file: Guardian moved above the lintel, Cycles samples 16, temple symbol (`UVMap_templeSymbol` + nodes).
- Problem: the user's save replaced the script's temple pass in the file (details in TASKS.md, Task 16).
- Backup of the file before the cliff runs: scratchpad `carve/NimortalCarved_user_backup.blend` (temporary folder; may be gone).

**Open items**
1. Task 16: user chooses how to recover the temple pass (A recommended / B / C, see TASKS.md); symbol fixes; working rule for Blender open while scripts run.
2. Task 16 next: ground, then baking, reduction, export, A11 perf probe.
3. Not committed (user's work): `Blender/Nimortal.blend`, `app/textures/templeMaterial.png`, `Blender/NimortalCarved.blend`, `appVisualTarget.png`.
4. Cold-start measurement needs a new end marker; store build, settings screen (D8), Guardian import tool (B28), LFS clean-up (B29).

**Resume point**
Task 16, step "DECISION PENDING": ask the user A/B/C for the temple pass, then continue with the symbol fixes and the ground.

---

### 2026-12-18

**Decisions (user, 2026-12-18)**
- Task 16 temple pass: option A (`--temple-only` rebuilds the symbol too).
- Symbol fixes accepted; working rule accepted (Blender closed or File > Revert before a script run; the user says when a save must be kept).
- The ground is not seen while playing: it appears only in rendered images (help section, presentation); no ground in `main.tscn`.

**Done**
- `NimortalCarved.blend` had a newer save (2026-12-18 15:23) with Extension Clip and a carved bump already on the symbol. Backup: scratchpad `carve/NimortalCarved_2026-12-18_1523.blend` (temporary folder).
- `templeSymbol.png` has no alpha (white on black), so Color stays the mix factor.
- `build_carved_poc.py --temple-only` now rebuilds the symbol: planar UV map on the gap's back wall (placement copied from the user's map), separate bake UV map `UVMap`, pigment 0.5, carved bump. Run on the file; previews checked by Claude.

**Open items**
1. User: judge the previews (game camera, wide view); the symbol's top is cut by the game camera (as in the user's placement).
2. Commit `NimortalCarved.blend`? (user's file, untracked).
3. Next: ground for renders only; cliff/temple tweaks; baking, reduction, export, A11 probe.

**Resume point**
Task 16: user feedback on the temple-pass previews.

**Update (2026-12-18, ground)**
- User: symbol position fine; commit `NimortalCarved.blend` (done, `085a6a2`, LFS); ground next.
- Ground first pass (render-only) via `--ground-only`: lumpy sand with ripples and grit, 293 stones, 72 dry shrubs; nothing under the stairs. The two saved cameras show little ground; checked on two temporary views (scratchpad `carve/g1/ground_front.png`, `ground_close.png`).

**Open items**
1. User: judge the ground (and whether a camera for help/presentation images should be saved in the file).
2. Then: cliff/temple tweaks (fainter ashlar joints, cliff fine detail, warmer sunlit tone); baking, reduction (cliff 57k tris), export, A11 probe.

**Resume point**
Task 16: user feedback on the ground.

**Update (2026-12-18, camera, cliff and temple tweaks)**
- User: ground kept as is. Camera for future renders: same front view as the game camera for now; help content not decided.
- Idea for later (user): automatic introduction on the first launch only (not on reset), also telling the legend of the Nim civilization and the fountain of eternal life. Not a task yet.
- Done: `CameraRender` in the file (game view, 1920×1080, active camera); cliff warmer with fine weathered lumps; fainter temple joints. Previews: scratchpad `carve/t1/` (`poc_render.png`, `poc_wide.png`, `poc_game.png`).

**Open items**
1. User: judge the cliff and temple tweaks.
2. Then: baking, reduction (cliff 57k tris), export to Godot, A11 perf probe.
3. Later: first-launch introduction / help (legend of the Nim civilization, fountain of eternal life).

**Resume point**
Task 16: user feedback on the cliff/temple tweaks, then plan the bake.

**Update (2026-12-18, bake)**
- User: keep the cliff/temple tweaks; bake decisions 1 A, 2 A, 3 ledge in the cliff texture, 4 as now, 5 replace assets in place (recorded in TASKS.md).
- `Blender/tools/bake_carved.py` written and run (≈ 11 min): cliff card 3,584 tris + 1024² texture; temple 487 tris + 1024² texture; OBJ meshes in `app/meshes/carved/`. Not yet wired into the game scenes.
- Found: Cycles no faster on the GTX 1080 than the CPU (OptiX needs a newer NVIDIA driver); CPU + OptiX + CUDA together stalled renders (≈ 1 h lost).
- **Problem:** the bake overwrote `app/textures/templeMaterial.png`, which held the user's uncommitted change; no copy kept by Claude.

**Open items**
1. User: was the uncommitted `templeMaterial.png` needed (can it be re-made from `Nimortal.blend`)? Restore the committed version from Git?
2. Then: wire mesh + textures into `main.tscn`/`temple.tscn`, silhouette and win-sequence checks, tests, A11.

**Resume point**
Task 16 bake step 2: user answer on the temple texture, then Godot integration.

**Update (2026-12-18, pause)**
- User: the overwritten temple texture is not an issue (can be regenerated). The user will try updating the NVIDIA driver.
- User asked about the long render/bake times: samples are low (16 for the bake, 48 for PoC previews), so not the cause. Probable causes (not measured): no GPU gain (driver too old for OptiX), Ambient Occlusion and Pointiness nodes in the cliff and temple materials, 57 k-tri cliff, ≈ 400 objects.

**State left in the working tree (not committed, on purpose)**
- `app/textures/mountainMaterial.png` and `app/textures/templeMaterial.png` now hold the new baked textures, but `main.tscn`/`temple.tscn` still use the old quad and temple meshes: **the game looks wrong if opened in Godot now**. To go back: `git restore app/textures/mountainMaterial.png app/textures/templeMaterial.png` (the bake can re-make them).
- New, untracked: `Blender/textures/baked/` (masters), `app/meshes/carved/` (OBJ meshes).
- Still the user's: `Blender/Nimortal.blend` (modified), `appVisualTarget.png` (untracked).

**Open items**
1. Bake step 2: silhouette check of the cliff card from the game camera and the win-sequence cameras (Guardian `(32, 12, 0)`, entry `(43.4, 9.2, 0)` and `(31, 7.5, 0)`).
2. Bake step 3–4: Godot: `mountain` node → mesh `res://meshes/carved/mountain_card.obj` (identity transform, card is in world space); `temple.tscn` mesh → `temple_carved.obj` (temple node's local space; doors `templeDL`/`templeDR` unchanged); unshaded materials; check doors, entry light, Guardian. Godot editor closed while editing scenes.
3. Bake step 5–6: 12 tests, user check in the editor, A11 probe, docs.
4. Render speed: re-time after the driver update (OptiX); if still slow, test without AO nodes.
5. Later: temple texture packing (black islands); first-launch introduction / help (legend, fountain of eternal life).

**Resume point**
Read this section and `TASKS.md` Task 16 ("RESUME HERE"). Ask the user whether the NVIDIA driver was updated; then bake step 2.

### 2026-12-19

**Done**
- User updated the NVIDIA driver (reported 581.80); `nvidia-smi` still shows 581.57 (reboot or install not finished? not verified).
- Blender 5.3 now lists the GTX 1080 under OptiX and renders with it (it failed before). Default-scene test (256 samples, 960×540): OptiX 1.4 s, CUDA 1.2 s (first OptiX run 6.0 s: kernel compile). Too simple to judge the carved scene.

- User chose A (2026-12-19). Timing on `NimortalCarved.blend` (CameraRender, 960×540, 48 samples, no denoise, file not saved), one run at a time:
  - CUDA 5.3 s; OptiX 171 s first run (one-time kernel build), 7.4 s second run; CPU 106 s.
  - CUDA and CPU images match (checked by Claude). Scripts `bake_carved.py` / `build_carved_poc.py` already use CUDA.
  - Bake time not re-measured (a bake is different work from a render); measure at the next bake.

**Open items**
1. Decision (user, 2026-12-19): keep CUDA; scripts set to CUDA-only devices (`build_carved_poc.py` had all devices on).
2. Bake step 2 onward (see 2026-12-18 pause section).

**Resume point**
Bake step 2 (silhouette check); Blender closed before any script.

**Update (2026-12-19, bake step 2: outline check)**
- Script (scratchpad `sil/silhouette.py`, file not saved): each camera rendered twice, A = 57 k cliff + ledge + ground, B = card OBJ with `mountainMaterial.png` unlit. Cameras: game (71, 14, 0), Guardian (32, 12, 0) yaw +0.55°, entry (43.4, 9.2, 0), entryGo (31, 7.5, 0); fov 12°. 8 renders, 90 s (CUDA).
- Result (checked by Claude): outline matches in all four views; no holes or misplaced edges.
- Found: (1) entry view: dark wedges at the far left and right of the top stair, where A shows a lit ledge. Probable cause: those spots are hidden behind the stairs from the game camera, so the card texture there holds the stairs' shadow. (2) Guardian and entry views: the cliff is softer (1024² texture magnified). (3) B renders were made with the Standard view transform for the whole frame, so temple and vessels look brighter in B: that comes from the test setup, not the bake.

**Open items**
1. User: accept the dark wedges (shown only during the win sequence) or fix them in the card bake.
2. Then bake step 3–4: Godot integration.

**Resume point**
User decision on the dark wedges; then wire the card and temple into Godot.

**Update (2026-12-19, bake steps 3–4: Godot)**
- Decision (user, 2026-12-19): accept the dark wedges for now (option A); judge them in the game on the phone.
- Meshes used as OBJ directly (Godot imports `.obj` as Mesh); no `.glb` step.
- `main.tscn`: `mountain` node → `res://meshes/carved/mountain_card.obj`, identity transform (old QuadMesh removed). `temple.tscn`: temple mesh → `res://meshes/carved/temple_carved.obj` (old ArrayMesh and shadow mesh removed); doors, materials and texture paths unchanged.
- Found and fixed: the door opening was half covered by a white triangle. Cause: the front face of the temple is one concave n-gon around the door hole, and Godot's OBJ importer fans it into wrong triangles. Fix: OBJ re-exported triangulated by Blender (same 487 tris); `bake_carved.py` now exports triangulated.
- Checked by Claude in Godot (screenshots from the game, Guardian, entry and entryGo cameras, doors closed and open): door opening shows the doors; open doors show the black passage and entry light. 12 tests pass.
- Godot editor not used; scene backups in scratchpad `scenes_backup/`.

**Open items**
1. User: open the project in the Godot editor and play a game to the win sequence.
2. Then bake step 5: A11 export, perf probe (≥ 45 fps), cold start, APK size; docs.
3. Later: dark wedges in the entry view; temple texture packing.

**Resume point**
User check in the editor; then A11 build and probe.

**Update (2026-12-19, user check in the editor)**
- User tested in the editor. Feedback: (1) the Guardian floats slightly above the lintel; (2) try other colour tones for the stairs; (3) inscriptions or figures on the temple side walls: the user will experiment on a copy of `NimortalCarved.blend` (original untouched).
- Measured (1): lintel top (gate cornice) y 6.82 in both files. In Godot the Guardian's lowest point is y 6.890 (7 cm above; node at y 7.853 in `main.tscn`). In `NimortalCarved.blend` its lowest point is z 6.765 (5.5 cm sunk into the cornice). The Godot position was never updated to the user's placement in Blender.

**Open items**
1. User: Guardian fix A (lower 7 cm, touching) or B (lower 12.5 cm, as in Blender).
2. User: stairs colour approach.
3. User: side-wall inscriptions on a copy; Claude bakes from it when ready.

**Resume point**
User answers on 1 and 2.

**Update (2026-12-19, Guardian and stairs)**
- Decisions (user, 2026-12-19): Guardian option A (touching the lintel); stairs option A (colour variants of the texture, user picks).
- Guardian: `main.tscn` node y 7.853148 → 7.783148; measured gap now 0.000 (lowest point y 6.820 = lintel top).
- Stairs: 4 variants made as `stairsMaterial.png` × tint (veins and shading kept): 1 sandstone (0.93, 0.80, 0.62), 2 honey (1.0, 0.90, 0.70), 3 ochre (0.80, 0.62, 0.42), 4 limestone (0.88, 0.84, 0.76). Game-camera comparison: scratchpad `stairs/sheet.png`; textures `stairs/stairs_<n>.png`. Project texture not changed yet.

**Open items**
1. User: pick a stairs variant (or ask for adjustments).
2. Then: A11 build and probe; user's side-wall inscriptions on a copy.

**Resume point**
User picks the stairs variant.

**Update (2026-12-19, stairs colour)**
- Decision (user, 2026-12-19): stairs variant 1 sandstone (texture × (0.93, 0.80, 0.62)); replaces `app/textures/stairsMaterial.png` in place (old version in Git). Checked by Claude on a game-camera screenshot; 12 tests pass.
- User will try other stair textures and side-wall inscriptions on copies of `NimortalCarved.blend`; will report if one is worth discussing.

**Open items**
1. A11 build and probe (perf ≥ 45 fps, cold start, APK size), then docs.
2. User experiments (stairs texture, side-wall inscriptions) on copies.
3. Later: dark wedges in the entry view; temple texture packing.

**Resume point**
Task 16 bake step 5: A11 build and probe (phone connected, adb Allow).

**Update (2026-12-19, push and A11 probe)**
- Pushed `39754f8..4581cc4` (user asked).
- Built `build/nimortal-task16.apk` and `build/perfprobe_task16.apk`: 56 MB each (Task 13: 57 MB).
- Perf probe on the A11 (avg fps, one run at a time, nothing else running):
  - Task 16 (carved scene): full scene 42.8 and 43.4 fps (two runs); no mountain 52.2; no stairs 46.1; no vessels 60; 3D at 50 % 60; Guardian close-up 60.
  - Baseline, same probe on `39754f8` (before the scene was wired, temporary worktree, removed): full scene 45.4; no mountain 53.6; no stairs 48.5; others 60.
  - So the carved scene costs ≈ 2–3 fps; the scene was already under 60 before (Task 10 measured 58.6 full scene; changes since then, e.g. Task 13 wider view or Task 15 flames, not measured separately). Phone warmed from 31.6 to 32.2 °C between runs.
- Cold start (new marker: `Start proc` → `OnGodotMainLoopStarted`, playbook §3): 5.40 (first after install, discarded) / 5.23 / 5.23 / 4.84 s. Not comparable with the old "reset" marker.
- Game build reinstalled on the phone.

**Open items**
1. User: frame rate below the 45 fps target (≈ 43): decide.
2. Docs once Task 16 closes.

**Resume point**
User decision on the frame rate.

**Update (2026-12-19, 3D resolution test)**
- Decision (user, 2026-12-19): option A, test 85 % and 75 % 3D resolution on the A11.
- Perf probe gained two configurations ("3D at 85 %", "3D at 75 %") and saves a screenshot of the full scene and each 3D resolution to `user://` (test code, not in the game APK).
- A11 results (one run, phone 34.2 → 34.6 °C): full scene 43.4 fps; 85 % 45.6 fps (worst 30 ms); 75 % 53.2 fps (worst 25 ms); 50 % 60.3 fps.
- Screenshots pulled from the phone (scratchpad `res/`, crop comparison `res/crops.png`): 85 % hard to tell from 100 %; 75 % slightly softer on vessel edges and flames; 50 % clearly soft. Judged on a PC screen, not on the phone.

**Open items**
1. User: choose 85 % or 75 % (or keep 100 %) after seeing it on the phone.

**Resume point**
User choice of the 3D resolution.
- Decision (user, 2026-12-19): option A, look at both on the phone. Built `build/nimortal-task16-3d75.apk` and `-3d85.apk` (temporary `rendering/scaling_3d/scale` in `project.godot`, restored afterwards; each APK checked to carry the setting). 75 % installed and launched first.
- User saw 75 %; 85 % installed and running on the A11 (2026-12-19).

**Resume point**
User choice: 75 % or 85 % (or 100 %); then set `rendering/scaling_3d/scale` in `project.godot`, tests, commit.

**Update (2026-12-19, user feedback after seeing 75 % and 85 % on the A11)**
- User: (1) jagged ("saw-like") outlines along the temple sides and thin step shadows on the right; (2) the lintel has 5 stepped blocks and the Guardian still sits above the top one (its shadow shows on it); (3) idea: move the camera closer, Guardian fully visible. No choice of 3D resolution yet.
- Checked by Claude:
  - (1) Crops from the phone screenshots at 100 / 85 / 75 % look the same: the jagged lines are the shadow edges baked into the cliff card texture (1024² stretched over the 2400×1000 card frame, ≈ 2.3× magnified), not the 3D resolution. Temple mesh edges themselves are smooth (MSAA).
  - (2) Underside of the Guardian measured over the lintel top (x 6.14–7.86): only the pendant touches; the bust's lower edge is 12–25 cm above (front 50 cm, it overhangs). Lowering 17 cm more seats the bust (pendant hidden in the stone); close-up screenshots scratchpad `gshot/glow_00.png`, `glow_17.png`. The dark ellipse on the lintel is the Guardian's shadow baked in Blender.
  - (3) Framing study at 1560×720 (A11): narrower fov + small tilt, Guardian top 20 px from the screen top. Vessels span 51 % of the width now, 58 % at zoom 1.15 (fov 10.44, pitch −9.68), 61 % at 1.2 (fov 10.01, pitch −9.48). Front-row vessels move down behind the bottom buttons (lowest base y 619 → 680 → 708). Screenshots scratchpad `frame/zoom_100/110/115/120.png`. Camera keeps height (keep_aspect), so other phone shapes keep the same vertical framing.

**Open items**
1. User: Guardian lowering; card texture resolution; camera zoom; 3D resolution.

**Resume point**
User decisions on the four points.

**Update (2026-12-19, layout test builds)**
- User idea: the three buttons in a vertical column on the right, camera closer. Claude's view given (common layout, right thumb, buttons over the cliff only; left-handers and a possible camera cut-out on the right are the drawbacks; the vertical span then limits zoom to ≈ 1.2).
- Decision (user, 2026-12-19): make both test builds and install them. Built with temporary edits (restored from Git; nothing committed): `build/test-column_z120.apk` (VBoxContainer anchored right-centre, 75 px from the edge; fov 10.01, pitch −9.48; 3D 75 %) and `build/test-bottom_z110.apk` (buttons at the bottom; fov 10.92, pitch −9.90; 3D 75 %). Screenshots scratchpad `layout/column_z120.png`, `layout/bottom_z110.png`. Same package: one installed at a time; column build installed first.

**Resume point**
User judges both on the A11; then decisions: layout + zoom, cliff re-bake, Guardian, 3D resolution.
- Decision (user, 2026-12-19): buttons on the side (right column) work better for the playable area. User idea: move the exit button to the right too, at its current height.
- Decision (user, 2026-12-19): exit button in the top-right corner (option A: 50 px from top and edge, ≈ 100 px above the column). Test build `build/test-column_exit_z120.apk` (temporary edits restored; nothing committed) installed on the A11. Screenshot scratchpad `layout/column_exit_z120.png`.

**Resume point**
User judges the column + exit build on the A11; then make the layout real (UI.tscn, camera, tests), then cliff re-bake, Guardian, 3D resolution.

**Update (2026-12-19, layout made permanent)**
- User: the column + exit build "feels really good" on the A11 → layout approved.
- Applied: `UI.tscn` buttons in a VBoxContainer (node name kept `HBoxContainer`, scripts use the path) anchored right-centre, 50 px from the edge; `quitButton` anchored top-right (50 px). `main.tscn` camera fov 12 → 10.01, pitch −10 → −9.48° (zoom 1.2). Final scene has its own UI (`UI_finalScene.tscn`), unchanged. 3D resolution not set yet (still 100 %).
- `test_ui.gd` layout test rewritten for the column, the exit corner, and a new check that no vessel sits under a button or off screen; mutation check: fails with the old UI. 12 tests pass.
- New user request: exit and reset buttons should look lit when enabled and dark when disabled (as delete and random do). Found: the "lit" look is the button pictures (`*Normal` dark, `*Pressed` light); the `light` TextureRect children are never shown (no script uses them).
- Decision (user, 2026-12-19): exit and reset dark whenever taps are ignored (option A), lit otherwise; install on the A11.
- Done: `UI.tscn` exit/reset normal picture = the light one, disabled = the dark one (`exitDisabled.png` no longer used in UI.tscn); `UI_finalScene.tscn` reset/exit use the light picture too. `UI.gd`: exit/reset darken to 75 % while held. `main.gd`: `_set_input_locked()` sets the root input flag and disables exit/reset together (replaces the three `set_disable_input` calls; also clears a held tint). New test `test_exit_reset_follow_input_lock` (mutation check: fails without the `disabled` lines). 13 tests pass. Screenshot of the three states scratchpad `btn/states.png`. Build `build/nimortal-task16-ui.apk` (100 % 3D resolution) installed on the A11.

**Open items**
1. User: check the button states on the A11.
2. Then: cliff re-bake at 2048 px for the new camera; Guardian lowered 17 cm; 3D resolution (75 / 85 %).

**Resume point**
User check of the button states; then the three pending decisions.

**Update (2026-12-19, cliff 2048, Guardian, 75 %)**
- Decisions (user, 2026-12-19): buttons work well on the A11; re-bake the cliff at 2048; lower the Guardian (17 cm); 3D resolution 75 %.
- `bake_carved.py`: card camera follows the new game camera (pitch −9.48°), card fov 15 → 12.5° (25 % taller than the game's 10.01°), render 4915×2048, `mountainMaterial.png` 2048×2048; new `--cliff-only` (temple bake and `templeMaterial.png` untouched). Bake 129 s on CUDA (11 min before the driver update, with the temple).
- Guardian node y 7.783 → 7.613. `project.godot`: `rendering/scaling_3d/scale=0.75`. Perf probe: new "3D at 100 %" configuration; restores the project's scale instead of 1.0.
- Screenshots (game, Guardian, entry, entryGo) checked by Claude: card covers every view; bust now sits on the lintel. 13 tests pass. APK 56.3 → 58.4 MB.
- A11 probe (phone 35.0 → 35.6 °C): full scene 47.6 fps (75 %); 100 % 37.1; 85 % 40.2; 50 % 60.2; no MSAA (at 75 %) 58.6; Guardian close-up 60. Zoom raised the cost (more screen covered by vessels and flames): 75 % now gives 47.6, not 53.
- Game build `build/nimortal-task16b.apk` installed on the A11.
- User question: the fire's outer side edge looks too abrupt against the glow; mute it or make it thinner? Discussed below.
- Decision (user, 2026-12-19): fire edge option A (bright colour to the edge, soft opacity fade).
- Shader `quadMeshShader.gdshader`: new uniforms `edge_brightness` and `edge_fade` (both 0 = original look; the vessels still use 0, so the game is unchanged). Versions rendered (brightness / fade): 1 slight 0.5 / 0.3, 2 medium 1.0 / 0.5, 3 strong 1.0 / 0.8. Comparison scratchpad `fire/entry_sheet.png`, `fire/game_sheet.png` (top left now, top right 1, bottom left 2, bottom right 3). Seen by Claude: dark rim gone in all three; the violet tint of the edge goes with it (flames turn white); 3 is the softest and narrowest-looking.

**Resume point**
User picks fire version 1–3; then set it in `vase.tscn`, tests, A11 build.
- Decision (user, 2026-12-19): fire version 2 (edge_brightness 1.0, edge_fade 0.5), set in `vase.tscn`. 13 tests pass; door-view screenshot checked by Claude (dark rim gone).
- A11 probe with the new fire (phone 33.0 → 34.0 °C): full scene 47.3 fps (was 47.6: no measurable cost); Guardian close-up 60. Build `build/nimortal-task16c.apk` (58.4 MB) installed on the A11.

**Open items**
1. User: check the fire on the A11.
2. Then Task 16 close-out: docs (EN/ES, appStatus), TASKS.md result; push.
3. Later: dark wedges in the entry view; temple texture packing; side-wall inscriptions and stair textures (user, on copies); settings screen (left-handed mirror, settingButton place).

**Resume point**
User check of the fire on the A11; then Task 16 close-out.
- User (2026-12-19): the fire "looks great" on the A11 (version 2 approved). Idea for later: a more suitable texture for the temple doors (now a plain light grey unshaded colour in `templeDoor.tscn`, no texture).

**Open items (later)**
- Temple doors texture (user idea).
- Dark wedges in the entry view; temple texture packing; side-wall inscriptions and stair textures (user, on copies); settings screen (left-handed mirror, settingButton place).

**Resume point**
User answer: close Task 16 (TASKS.md result, docs EN/ES, appStatus) and push.
- Decision (user, 2026-12-19): close Task 16 and push. Added to the "later" list (user): review the Guardian's texture.
- Task 16 closed: `TASKS.md` (bake steps 5–6, result, "Set aside for later" list), docs EN/ES (README, 02, 03, 04, 06; `main.gd` line map refreshed), `appStatus.md` entry. Version name still 0.1.1 (not bumped; no new number from the user).

**Open items (later)** — see `TASKS.md` Task 16 "Set aside for later": temple doors texture, Guardian texture review, dark wedges, temple texture packing, stair textures and inscriptions (user), first-launch introduction, settings screen, untraced frame-rate drop.

**Resume point**
Task 16 done and pushed. Next: user picks the next task (from the "later" list or new).
- User (2026-12-19): next task = temple doors texture → Task 17 opened in `TASKS.md` (origin + analysis). Options proposed; waiting for the user's choice.

**Resume point**
Task 17: user picks door style and method.
- Decision (user, 2026-12-19): Task 17 doors = dark bronze, baked in Blender; renders first. Previews made on a scratch copy of `NimortalCarved.blend` (Blender was open; original untouched): v1 panels + studs + bosses, v2 gilt temple symbol across both leaves, v3 patina + dull symbol.

**Resume point**
Task 17: user picks door variant v1/v2/v3.
- Decision (user, 2026-12-19): door variant v2. Baked with `Blender/tools/bake_doors.py` (second run fixed black squares at the rail/stile overlaps); wired in `templeDoor.tscn` / `temple.tscn` (right door uv1_offset 0.5). Godot screenshots checked (closed, half open, open, play view); 13 tests pass. APK `build/nimortal-task17.apk` built; **not installed: the A11 was not connected** (`adb: no devices`).

**Resume point**
Task 17: connect the A11 → install `build/nimortal-task17.apk`, user check; then docs and close.
- 2026-12-19: A11 connected; `build/nimortal-task17.apk` installed and running.

**Resume point**
Task 17: user check of the bronze doors on the A11; then docs and close.
- User (2026-12-19): doors "look great" on the A11. Decision (user): remove the temple symbol from the wall (redundant with the doors), option A: `SYMBOL_ON = False` in `build_carved_poc.py`, `--temple-only` rebuild of `NimortalCarved.blend` (Blender closed, backup taken), new `bake_carved.py --temple-only` (cliff card kept). Temple re-bake running.
- Temple re-baked without the symbol (49 s; cliff card unchanged). Screenshots checked; 13 tests pass; `build/nimortal-task17b.apk` installed and running on the A11.

**Resume point**
Task 17: user check (wall without symbol) on the A11; then docs and close.
- User (2026-12-19): on the A11 the Guardian's head was missing (helmet and neck dress visible). Claude's checks: A11 screenshot confirmed it (app as the user left it, after playing). Same phone: builds `task16c` and `task17` show the head; `task17b` reinstalled and freshly started also shows the head. The two APKs differ only in the temple mesh (rounding in 3 vertices + new UVs). So not reproducible on a fresh start; probably triggered by something during play (Guardian animation / reset?). Not traced yet.

**Resume point**
Task 17: find when the Guardian's head disappears on the A11 (user's steps); symbol-free wall not yet checked by the user.
- User does not remember the steps before the missing head. Claude tried on the A11 (`task17b`), with screenshots: fresh start, Home and back, exit and reopen, screen off/on, a full game played by adb taps until a loss (Guardian close-up and `playerLose` animation, 24 frames), reset. Head visible in every frame; no Godot errors besides the known `!is_inside_tree()` line at start. **Not reproduced.** Unknown cause; not yet checked: a win (`playerWin`, entry camera, final scene and back), random mode, long sessions.

**Resume point**
Task 17: user decides how to go on with the missing-head report (watch item / longer automated test / search Godot issues on blend shapes on Adreno); symbol-free wall still to be checked by the user.
- Decision (user, 2026-12-19): missing head → option A (watch item). Wall without the symbol "looks good". Task 17 closed: TASKS.md result, Task 16 later list updated, docs EN/ES (README, 02, 04), appStatus entry; pushed.
- Next (user): inscriptions or figures on the side walls, in a copy of `NimortalCarved.blend` (current file has no wall symbol), then discuss.

**Resume point**
Task 17 done and pushed. Waiting for the user's side-wall experiment (file name of the copy) or another task.
- Decision (user, 2026-12-19): Task 18 = Settings button in the bottom-right corner, with a placeholder screen. Done: button follows the input lock (lit/dark like exit and reset); placeholder ("Settings", "Coming soon", Close) dims the game and blocks taps. 14 tests pass (mutation-checked). `build/nimortal-task18.apk` installed on the A11. Open point: Android Back still quits the app while the placeholder is open.

**Resume point**
Task 18: user check on the A11 (button place, placeholder; Back behaviour to decide); then docs and close.
- User check (2026-12-19) on the A11: Settings button position/look correct, darkens correctly, placeholder good, Close works. Back-button question not answered yet.

**Resume point**
Task 18: user decides Android Back with the placeholder open (close screen vs leave app); then docs, close, push.
- Decision (user, 2026-12-19): option A, Android Back closes the settings screen first. Done (`close_on_back` group in `SceneManager`), 15 tests pass, checked on the A11 via adb. Docs EN/ES and `appStatus.md` updated. Task 18 completed and pushed.

**Resume point**
Tasks 1–18 done. Next options: side-wall inscriptions (user preparing the file), settings content, or an item from the "Set aside for later" list in `TASKS.md` (Task 16).
- Decisions (user, 2026-12-19): Settings content = language, music/sounds, Help pages; 1A three tasks (19 language, 20 Help, 21 audio); 2A tabs Settings | Help; 3: Device option kept for now. Claude's reading to confirm: English default, Device optional.
- Task 19 built: `Settings` autoload + `user://settings.cfg`, `locale/es.po`, tabbed window. 17 tests pass. `build/nimortal-task19.apk` on the A11; English at start, Spanish kept after restart.

**Resume point**
Task 19: user check on the A11 and review of the Spanish text; confirm English default; then docs, close; next Task 20 (Help pages: Claude drafts texts first).
- User check (2026-12-19): Task 19 "Everything looks perfect"; English default confirmed. Docs EN/ES (01–05, README), `appStatus.md` updated; Task 19 closed and pushed. Session paused.

### Open items

- Task 20 (Help pages): waiting for the user's help content; Claude then builds paginated pages (Back / Next, swipe, page counter) in English and Spanish inside the Help tab.
- Temple texture: user preparing side-wall inscriptions/figures on a copy of `NimortalCarved.blend` (will give the file name).
- Task 21 (music, volume, sounds on/off): audio buses + saved in `Settings`; sound sources to choose.
- "Set aside for later" list in `TASKS.md` (Task 16): Guardian texture, dark wedges in the entry view, temple texture packing, stair textures, first-launch introduction, left-handed mirror idea, untraced fps drop, watch item missing Guardian head.
- Phone: the A11 has `nimortal-task19.apk` installed (language set to Español by Claude's test).

**Resume point**
Tasks 1–19 done and pushed (`main`). Next session: start Task 20 with the user's help content, or the temple texture file if ready. Before working: Blender closed for scripts writing `NimortalCarved.blend`; Godot editor closed for scene edits/exports.

---

### 2026-12-24

**Done**
- Read this file and `appStatus.md`. Reviewed the user's Help drafts (`app/images/NimHelp_page1.png`, `NimHelp_page2.png`, `help_texts*.txt`, font `app/fonts/GrenzeGotisch`): comments given in chat (readability of black text on the cliff, typo "os", "level" vs "row", missing Exit/Settings/selection rule, build in Godot with Labels + `es.po` rather than images). Help options A/B/C (static pages; camera video in Help; static only) proposed, recommendation A (static Help now, camera flight as a first-launch intro later); `CameraAnimated` lasts 48 frames at 24 fps (2 s).
- Task 22 opened (temple facade: inscriptions and four fixed holes; numbered 22 so Help = 20 and audio = 21 stay as decided). Decision (user, 2026-12-24): edit the copy in place, holes 0.276 m, delete the squares.
- `Blender/tools/facade_holes.py` applied to `Blender/NimortalCarved_copy.blend` (backup scratchpad `holes/NimortalCarved_copy_backup_2026-12-24.blend`): 18 old holes closed, 4 new holes at the red squares, user UV maps kept; renders checked by Claude.

**Not committed (on purpose, waiting for the user)**: `NimortalCarved_copy.blend`, `templeWalls.png`, `templeInscriptions.png`, `facade_holes.py`, `TASKS.md`, this file. The user's own uncommitted changes (`main.gd` `cameraOrigin` 71.4, `main.tscn`, `vase.tscn`, `vase.gd`, `project.godot`, `Nimortal.blend`) left untouched.

**Open items**
1. User: check the facade in Blender.
2. User: master file (rename the copy to `NimortalCarved.blend`?) and commit.
3. Then: temple re-bake, Godot, tests, A11; docs.
4. Help menu: user's choice A/B/C (after Task 22).

**Resume point**
Task 22: user check of the new facade in `NimortalCarved_copy.blend`; then the master-file decision.
- User (2026-12-24): facade checked; game camera stays at x = 71 (`main.gd` `cameraOrigin` set back to 71.0); `NimortalCarved.blend` replaced with the copy's content; `build_carved_poc.py` full build / `--temple-only` now refuse without `--force`. Committed.

**Resume point**
Task 22: temple re-bake (`bake_carved.py --temple-only`), Godot screenshots, tests, A11.
- Temple re-baked (329 tris, 42 s); 17 tests pass; Godot screenshots checked by Claude; `build/nimortal-task22.apk` (60.0 MB) installed and launched on the A11 (screen was off, not seen by Claude). Committed, not pushed.

**Resume point**
Task 22: user check on the A11; then docs EN/ES, `appStatus.md`, close and push. Then the Help menu choice (A/B/C).
- User (2026-12-24): A11 checked, "It looks good". Task 22 closed: TASKS.md result, docs EN/ES, `appStatus.md`; pushed.

**Resume point**
Tasks 1–19 and 22 done. Next: Help menu (Task 20), user's choice A/B/C (A recommended: static pages built in Godot now, camera flight as a first-launch intro later).
- Decision (user, 2026-12-24): Help = option A; sub-decisions 1A 2A 3A 4A 5A (recorded in TASKS.md Task 20). Built: three Help pages (legend, how to play, buttons), Back / Next, counter, swipe; window 1020 × 620; Grenze Gotisch + OFL.txt; 19 tests pass; `build/nimortal-task20.apk` on the A11 (Help opened and swiped by Claude via adb). Committed, not pushed.
- Found: the user's drafts `app/images/NimHelp_page1/2.png` are inside `app/`, so the export packs them into the APK (≈ 1.1 MB) although nothing uses them.

**Resume point**
Task 20: user check on the A11 and review of the new texts; where to keep the drafts; then docs, close, push.
- User (2026-12-24): "A11 checked, texts are fine, move the drafts to drafts/". Drafts moved to `drafts/` (not committed; `.import` files deleted). Docs EN/ES, `appStatus.md`, TASKS.md: Task 20 completed. Pushed.

**Resume point**
Task 20 done. Next candidates: Task 21 (music and sounds); first-launch intro from `CameraAnimated`; Task 16 "Set aside" list.

### 2026-12-24 (afternoon) — Task 23

- Set aside (user): music and sound sources (Task 21); new final-scene video `app/videos/finalScene_v02.mp4`.
- Task 23 Guardian texture: decisions 1C (new look) → white marble; 2A (re-unwrap, large symbol islands, 1024²); 3A carved; warm veins moved off the symbols; symbols filled with the vessels' engraving orange. Baked, in game, checked by the user on the A11. Helix on the neck piece small, accepted.
- Master: copy had the pre-Task-22 facade → option A (user): Guardian merged into `NimortalCarved.blend`. Completed and pushed.

**Resume point**
Task 23 done. Decision (user, 2026-12-24): final scene option B (Godot, baked statues + shader fountain) = Task 24, starts next session: begin with the open questions in TASKS.md Task 24 (body licence, robe motifs or none, four poses), then robes and poses. Later: Task 21 audio (user collecting sources), first-launch intro from `CameraAnimated`, Task 16 "Set aside" list.
- Final scene (user, 2026-12-24, to consider; no decision): new AI clip `app/videos/finalScene_v02.mp4` (CapCut AI, watermark, sparkles fall instead of rising, cold grey cave vs warm game). User asks whether our own scene could be built from `Blender/finalScene_reference_01.blend` (male / female base bodies with rigs, Guardian helmet and neckdress on them, no robes yet), `fotograma1/2.jpeg` (keyframes of the clip), `statue.jpeg` (robed male statue drawing). Claude's assessment: feasible in Blender (pre-rendered video) or in Godot (baked statues + cave, shader fountain); robes are the biggest job. To decide in a future session.

### 2026-12-25 — Task 24 started

- Decisions (user): base bodies = Blender "Human Base Meshes"; 2A plain robes; 3A tall cap kept; 4A four poses; 5A `finalScene_v02.mp4` moved to `drafts/` (untracked). Licence: CC0 according to CG Channel; bundle's own licence text not checked.
- First test robe on the male body: `Blender/tools/build_statue_robes.py` (about 45 s; reads `finalScene_reference_01.blend`, never writes it). Skirt and over-skirt by cloth simulation, sash cut from the torso, belt; left forearm raised and hand opened, right arm as the user posed it. Output (untracked): `Blender/finalScene_statue_test.blend`, views `drafts/robe_test_male.png`.
- Seen by Claude in the views: small pinched folds on both hips of the over-skirt; uneven sash edge at the left armhole; chest and belly shape still shows a little through the sash.

**Resume point**
Task 24: user review of the test robe; then fix the points above, second male pose, two female statues.

**Update (2026-12-25, poses)**
- User reviewed the test robe and named the four poses (see `TASKS.md` Task 24); asked whether the two new ones complicate the scene. Claude: no, four separate statues were already planned; the raised arm needs head room in the frame.
- New `Blender/tools/statue_poses.py` (all poses; three previews in parallel took 32 s); `build_statue_robes.py` uses it. `male_pose1` dressed: `Blender/finalScene_male_pose1.blend`, `drafts/male_pose1_robe.png`. Bodies of `male_pose2` and `female_pose2`: `drafts/pose2_previews.png`. All untracked. `finalScene_statue_test.blend` not changed (Blender was open).
- Still open: robe faults of the first test (not touched), raised arm very close to the collar rim in `male_pose2`; user answers on robe style, helmet back, female cap.

**Resume point**
Task 24: user review of the poses and the three answers; then robe faults and the other three statues.

**Update (2026-12-25, hands and neckpiece)**
- User feedback: fingers together (`hand.png`), attire must not pass through the neckpiece, neckpiece smaller and closer to the neck; poses of `pose2_previews.png` are fine.
- Cause of the clipping: the neckpiece took no part in the robe script. Now the neckpiece is scaled (male 0.72, female 0.74) and the sash ends inside the thickness of its wall, so it looks tucked underneath (a cut, not a collision).
- Also: sash folded first and trimmed last (clean edges), gap behind the belt closed, pinched hip folds closed; the settled skirts can be cached (third argument), about 35 s per run instead of 50.
- `female_pose1` keeps the user's own hands (index finger raised); only its neckpiece changed.
- Views: `drafts/male_pose1_robe_v2.png`, `drafts/poses_v2.png`; model `Blender/finalScene_male_pose1.blend` (all untracked).
- Seen by Claude: small notches in the folds on top of the left shoulder, close up only.

**Resume point**
Task 24: user review of the hands, neckpiece and sash; open answers: placement, helmet back, female cap; then dress `male_pose2` and the two female statues.

**Update (2026-12-25, neckpiece depth)**
- User: after the uniform scaling the back of the neckpiece sat inside the body; idea: raise it a little and scale it front to back. Done: width as before, depth x 1.35 and + 2 cm (male), x 1.25 and + 1.5 cm (female), front kept on the chest. Part of the back half inside the body: male 46 % to 16 %, female 41 % to 17 % (the rest is the lower rim seated in the shoulders).
- Sash now reaches the neckpiece (height limit raised) and its folds are spread over the shoulder: the notches of v2 are gone.
- Views `drafts/male_pose1_robe_v3.png`, `drafts/female_neckpiece_v3.png`; model `Blender/finalScene_male_pose1_v3.blend` (new name: Blender was open). Untracked.

**Resume point**
Task 24: user approval of `male_pose1` v3; open answers: `female_pose1` hands, placement, helmet back, female cap; then dress `male_pose2` and the two female statues.

**Update (2026-12-25, four statues dressed)**
- User: `male_pose1` v3 approved; dress the other three.
- `build_statue_robes.py` now takes the pose name; `male_pose1` rebuilt with it gives the approved views (1 pixel of difference). Females: sleeveless bodice over both shoulders, hanging from the bust to the belt; over-skirt hem mirrored.
- Relaxed hands touched the skirts: left arm of `male_pose2` and right arm of the user's `female_pose1` moved outwards (about 4 cm at the hand for the latter); overlap now 0 mm.
- Files (untracked): `Blender/finalScene_male_pose2.blend`, `finalScene_female_pose1.blend`, `finalScene_female_pose2.blend`; `drafts/four_statues.png`, `drafts/<pose>_robe.png` (for `male_pose1` the current one is `male_pose1_robe_v3.png`).
- Unchanged, waiting for the user: female cap, helmet back, `female_pose1` fingers, placement, deletion of the two old test files.

**Resume point**
Task 24: user review of the three new statues and the open answers; then session 2 (cave, fountain base, floor; decimate statues to about 8,000 triangles each and bake).

**Update (2026-12-25, statues finished)**
- Decisions (user): 1A–6A (see `TASKS.md` Task 24). Done: cap rim from the hairline to the nape, above the ears (`fit_cap()` in `statue_poses.py`), right hand of `female_pose1` closed; `finalScene_statue_test.blend` and `finalScene_male_pose1.blend` deleted (untracked files, replaced by `finalScene_male_pose1_v3.blend`).
- Views: `drafts/four_statues.png`, `drafts/female_cap.png`, `drafts/female_pose1_robe.png`, `drafts/female_pose2_robe.png`.

**Resume point**
Task 24, session 2: user's choices for the cave (colour, detail, sparkles, statue stone, committing the models); then cave, fountain base and floor; then reduce and bake.

**Update (2026-12-25, cave draft)**
- Decisions (user): all recommendations for session 2 (see `TASKS.md` Task 24). Statue models and reference file committed (LFS, `4192d8e`).
- New `Blender/tools/statue_join.py` (dressed statue to one mesh, about 65,000 triangles for the draft) and `Blender/tools/build_final_scene.py` (cave, fountain, floor, lights, two cameras; 50 s with both full-size renders).
- Camera: vertical view 35 degrees, height about 0.4 m, looking up 7 degrees; start 5.40 m and end 5.85 m from the fountain. Derived from the statue sizes in `fotograma1/2.jpeg` (an estimate). Rendered at 1560 x 720 (A11 screen).
- Files (untracked): `Blender/finalScene_cave_draft.blend`, `drafts/cave_draft_start.png`, `drafts/cave_draft_end.png`.
- Seen by Claude: veins cross some faces; stalagmites look like small fir trees; sparkles more yellow than orange. The draft is a Cycles render, not the game: triangles and frame rate not checked.

**Resume point**
Task 24, session 2: user review of the cave draft; then the corrections, reduction and bake.

**Correction (2026-12-25, camera direction)**
- User: the movement goes towards the fountain; the names of the two draft images were swapped. Checked against `drafts/finalScene_v02.mp4`: first frame = `fotograma2.jpeg` (far), last frame = `fotograma1.jpeg` (near). The entry above has it the wrong way round: start is 5.85 m and end is 5.40 m from the fountain.
- Swapped in `build_final_scene.py`, `finalScene_cave_draft.blend` (camera names) and the two draft images.

**Update (2026-12-25, corrections and bake)**
- Decisions (user): 1A, 2A, 3A, 4A, 5A (see `TASKS.md` Task 24). Pushed up to `54400fa`.
- Corrections done in `build_final_scene.py` and `statue_join.py`; scene saved as `Blender/finalScene_cave_v2.blend` (untracked).
- New `Blender/tools/bake_final_scene.py`: the camera moves only 45 cm, so cave, props and statues are each rendered once from half way (2048 x 1024) and projected on reduced meshes: cave 6,000, props 9,000, statues 4 x 8,000 = 47,000 triangles, 3 textures, no UVs. Output in `Blender/final_scene_bake/`. The wet reflection is part of the cave texture.
- Check: baked version against the full Cycles scene, both camera ends: 0.14 % and 0.18 % of the pixels differ by more than 12 %, mainly floor reflections and statue edges.
- Limit: the pictures are right only near this camera path; a longer or sideways move needs a new bake.
- Not checked: Godot, A11 frame rate.

**Resume point**
Task 24: user review of `drafts/cave_baked_start.png` and `cave_baked_end.png`; then session 3, `finalScene.tscn` in Godot.

**Update (2026-12-25, final scene in Godot)**
- Decisions (user): 1A, 2A, 3A (see `TASKS.md` Task 24).
- `finalScene.tscn` and `finalScene.gd` rebuilt: the video player is replaced by a 3D world (3 baked meshes, light column, 700 rising sparkles). Camera from 5.85 m to 5.40 m in 8 s, then the reset button fades in; exit is available all the time. New shaders `projected_bake`, `fountain_light`, `fountain_sparkles`; meshes in `app/meshes/finalScene/`, textures `app/textures/finalScene_*.png`.
- Found and fixed: with additive blending ALBEDO is added directly to the screen colours (no linear conversion); `use_physical_light_units` makes the background 30,000 times brighter unless `background_intensity` is set (a hole in the cave mesh showed white).
- Tests: `test_final_video_covers_screen` replaced by `test_final_scene_layout`; new `test_final_scene.gd` (direction of the move, length, reset button). 20 pass.
- A11 (`build/nimortal-task24.apk`, 65.3 MB, installed): final scene opened directly with `--esa command_line_params "--print-fps,--scene,res://scenes/finalScene.tscn"`: 60 fps in 20 of 22 readings, 52 and 57 in the first two seconds. Reset tap returns to the game.
- Older and harmless: the reset tap logs `can_process ... !is_inside_tree()`; `nimortal-task23.apk` does the same.
- Not checked: the whole path from a won game on the phone. The old video `app/videos/0001-0240.ogv` is no longer used but is still in the app (7.6 MB).

**Resume point**
Task 24: user check on the A11 (win a game, watch the ending); decision about the old video; then docs EN/ES and `appStatus.md`.

**Update (2026-12-25, user's revision of the final scene)**
- User, before approving: remove or shrink the marked stalagmites (`drafts/cave_draft_end_revision.png`); try cooler tones and light as in `finalScene_v02.mp4`; stronger perspective from below as in the clip.
- Lens of the clip, estimated from the lean of the front male and the horizon in `fotograma1.jpeg`: vertical view about 59 degrees, tilt about 13 degrees, camera about 3 m from the fountain (ours: 35, 7.5, 5.4 m).
- Seven test renders without the stalagmites, half size: `drafts/light_lens_variants.png` and `drafts/variant_*.png` (untracked). Game and Blender scripts not changed.

**Resume point**
Task 24: user's choice of lens, light, stone and stalagmites; then new bake, Godot update, A11 check.

**Update (2026-12-25, second look of the cave)**
- Decisions (user): 1A, 3A, 5A; 4A with less weathered statues; lens undecided between the present one and 45 to 48 (see `TASKS.md` Task 24).
- The lens numbers are vertical angles in degrees, not millimetres: 35 = 38 mm, 45 = 29 mm, 48 = 27 mm, clip 59 = 21 mm (full-frame equivalents).
- `build_final_scene.py`: new light, rock and `statue_stone`, no stalagmites, option for the lens (35, 45, 48) with its own camera distance and statue places. Renders `drafts/cave_v3_lenses.png` and `cave_v3_lens*.png`; scene `Blender/finalScene_cave_v3_lens45.blend` (untracked).
- The game still has the gold version. `bake_final_scene.py` still has limits set for 35 degrees: adapt them if a wider lens is chosen.

**Resume point**
Task 24: user picks the lens and approves the look; then bake, Godot (with colour controls), tests, A11.

**Update (2026-12-25, second look in the game)**
- Decisions (user): 1A (45 degrees), 2A.
- Baked at 45 degrees (`Blender/final_scene_bake/`, 47,000 triangles; 0.12 % and 0.17 % of the pixels differ from the full scene). Camera 4.43 m to 4.05 m in 8 s.
- New `app/scripts/finalSceneLook.gd` on the node `world` of `finalScene.tscn`: `light_colour`, `scene_tint`, `scene_brightness`, live in the editor and animatable.
- Mistake found and fixed: `tan_half` was left at the old lens and the pictures landed in the wrong place, while all tests passed. New `test_values_match_the_bake` compares the scene with `projector.json` (fails with the old value). 22 tests pass.
- A11 (`build/nimortal-task24b.apk`, installed, final scene opened directly): 60 fps in 24 of 25 readings, 49 in the first second; no errors in the log.
- Editor: the scene opens without errors (headless); the sliders were tested by script, not by hand in the editor.
- Not checked: the whole path from a won game on the phone.

**Resume point**
Task 24: user check on the A11 and of the colour controls; decision about the old video; then docs EN/ES, `appStatus.md`, push.

**Update (2026-12-25, vessel fire and sparkle speed)**
- Vessel fire: the flame started just under the rim in the middle of the mouth, but the near rim is lower on the screen, so the opening showed. It now starts 0.08 lower (`vase.tscn`, 1.56 to 1.48) and narrows at its base to the mouth (`base_pinch` 0.25 in `quadMeshShader.gdshader`). Checked on the A11: `drafts/vessel_fire_a11.png`.
- Sparkles: `sparkle_speed` on the node `world` of `finalScene.tscn`, default 3 (three times faster than before); it can change or be animated without jumps, and the sparkles now also show in the editor.
- 23 tests pass (new `test_sparkle_speed`). A11: final scene 60 fps in 17 of 19 readings (51 and 53 at the start); game 53 to 58, before 55 to 58. Those readings were taken just before a last one-line fix (start position of the sparkles); the installed `build/nimortal-task24c.apk` has it.

**Resume point**
Task 24: user check of both changes; decision about the old video; then docs EN/ES, `appStatus.md`, push.

**Update (2026-12-25, Guardian on the lintel, old video deleted)**
- Decisions (user): ending and vessel fire approved; 2A (delete `app/videos/0001-0240.ogv`). APK 65.3 to 57.8 MB.
- Guardian (`main.tscn`): x 7.0885 to 7.8185 (0.73 forward), y 7.613 to 7.583 (0.03 down). Before, the bust stood behind its own baked shadow, over the dark back half of the lintel, with the neck symbol inside the stone. Images: `drafts/guardian_lintel_before_a11.png` (user's lost game), `guardian_lintel_before_after.png`, `guardian_lintel_a11.png`.
- 23 tests pass; A11 (`build/nimortal-task24d.apk`, installed) 55 to 58 fps in the game. The close-up after a game was checked on the PC only.
- Seen, not changed: black band behind the bust. The back of the lintel top and the floor of the niche are at the same height, so it was probably baked without light; it needs a temple re-bake or a texture touch-up.

**Resume point**
Task 24: user check of the Guardian; decision about the black band; then docs EN/ES, `appStatus.md`, push, close.

**Update (2026-12-25, black band and documentation)**
- Guardian position approved (user). Black band: `Blender/tools/fix_lintel_band.py` paints shaded sandstone on the back of the lintel top and on the niche floor in `templeMaterial.png`; only those two places change (checked by comparing the pictures). It must run once after every temple bake. Images: `drafts/guardian_black_band_fixed.png`, `guardian_black_band_a11.png`.
- 23 tests pass; A11 (`build/nimortal-task24e.apk`, installed): game 57 to 59 fps, no errors in the log.
- Documentation EN/ES (01, 02, 04, 05, 06, README) and `appStatus.md` updated for Task 24.
- Untracked, not in Git: the three scene files `Blender/finalScene_cave_*.blend` (15 MB each); `v3_lens45` is the one in the game and can be rebuilt with the commands of document 04 section 8.

**Resume point**
Task 24: user check of the black band; then close the task and push.

**Update (2026-12-25, Task 24 closed)**
- Decisions (user): black band approved; `Blender/finalScene_cave_v3_lens45.blend` added to Git; the user's own pending edits stay uncommitted. Task 24 completed.

**Resume point**
Task 24 closed and pushed to GitHub (2026-12-25). Choose the next task: Task 21 (music and sounds), first-launch introduction or store build.

**Session closed (2026-12-25)**
- Done today: Task 24 (3D final scene) completed, documented and pushed (`9fc5079`). The commit with these closing notes is local.
- Next (user): audio resources, if ready. Task 21 is written in `TASKS.md` with its open questions; nothing is decided yet.
- If the audio is not ready: first-launch introduction, or the store build for Google Play (Claude's recommendation).
- Uncommitted on this PC only, the user's own edits, left as they are by decision 3A: `Blender/Nimortal.blend`, `app/project.godot`, `app/scenes/main.tscn`, `app/scenes/vase.tscn`, `app/scripts/vase.gd`.
- Still unchecked: cold start time since Task 16; the Guardian close-up after a game on the A11 with the last build (`build/nimortal-task24e.apk`, installed).

**Resume point**
Start Task 21 (`TASKS.md`, last section): ask for the audio files and go through the open questions.

### 2026-12-27 — Task 21 started

- User brought nine audio files with their links; decisions recorded in `TASKS.md` Task 21.
- Pixabay terms read: commercial use in the game looks allowed, no credit needed. `finalSceneMusic` is labelled AI-generated on its page. OpenGameArt refuses automated reading (403): "Cave Theme" is OGA-BY 3.0 / CC0 according to a search result only; "Stone Door" unknown.
- Originals moved to `audio_sources/` (checksums unchanged); trimmed mono copies at -3 dB peak in `app/audio/`, music unchanged. Not listened to by Claude; nothing wired in the game yet.

**Resume point**
Task 21: user confirms the two OpenGameArt licences, listens to the copies and approves the commit of the pending edits; then buses, players, settings sliders, tests, A11.

**Update (2026-12-27, licences)**
- User copied both OpenGameArt pages to `openGameArt.txt` (moved to `audio_sources/`): "Stone Door" by bonebrah is CC0; "Cave Theme" by Brandon75689 is offered under OGA-BY 3.0 and CC0. No credit needed under CC0. The user also wrote to the author of "Cave Theme"; answer pending, not blocking.

**Resume point**
Task 21: user listens to the copies in `app/audio/` and approves the commit of the pending edits; then buses, players, settings sliders, tests, A11.

**Update (2026-12-27, sounds in the game)**
- User: sounds fine; the five pending edits committed (`f09b2d5`).
- New autoload `Audio` (`app/scripts/audio.gd`), buses Music and Sounds, two sliders in Settings (0 = off, saved). Select and put-out sounds for both players, button click (not on exit), reset, Guardian (win / loss), doors; one music for the game and one for the final scene, with a 1 s fade-out between them. A reset stops the Guardian's laugh, which is 1 s longer than his animation.
- Start volumes chosen by Claude, to confirm: music 0.5, sounds 1.0.
- 26 tests pass (new `test_audio.gd`). Found and fixed: an old UI test tapped the new music slider and wrote to the real settings on the PC; the test runner now uses its own settings file.
- A11 (`build/nimortal-task21.apk`, 63.4 MB, before 57.8; installed): 54 to 58 fps in the game; the phone pauses the audio after Home and resumes it on return.
- Harmless: when the program closes with music playing, Godot logs "resources still in use at exit".
- Not checked: how it sounds in the game; a whole won game on the phone with audio.

**Resume point**
Task 21: user check by ear on the A11; then docs EN/ES, `appStatus.md`, close and push.

**Update (2026-12-27, first feedback on the sounds)**
- User has not won a game yet. `selectVase` 25 % lower (done, `build/nimortal-task21b.apk`); background music and Guardian sounds stay until the user finds alternatives; a victory sound is missing (file and moment to decide). Details in `TASKS.md` Task 21.

**Resume point**
Task 21: user picks the victory sound and its moment, wins a game on the A11; then docs EN/ES, `appStatus.md`, close and push.

**Update (2026-12-27, doors)**
- Correction: the user had won a game on the A11. New door sound (Pixabay licence, see `audio_sources/README.md`), 2.4 s; `main.gd` takes the door time from the length of the sound, and the fade to black from both. 26 tests pass, one now compares the end of the doors with the end of the sound.
- `build/nimortal-task21c.apk` installed on the A11; the new doors not yet seen or heard there by the user.

**Resume point**
Task 21: user check of the doors; victory sound (file and moment A/B/C); then docs EN/ES, `appStatus.md`, close and push.
- User (2026-12-27): doors approved on the A11; commits pushed at the user's request.

**Resume point**
Task 21: victory sound (file and moment A/B/C); then docs EN/ES, `appStatus.md`, close and push.

**Update (2026-12-27, victory sound)**
- User's `gong.wav` (Pixabay licence) in the game as `victory.wav`: starts when the last fire is out, 1 s before the Guardian's growl; the end of the gong runs under the growl. 25 of 26 tests passed in the first run: `test_sparkle_speed` measures time and ran during the APK export; alone it passes (3 of 3). `build/nimortal-task21d.apk` installed on the A11; not yet heard by the user.
- Documentation EN/ES started at the user's request.
- Documentation EN/ES (01 to 05, README) and `appStatus.md` updated for Task 21.

**Resume point**
Task 21: user check of the gong (sound and moment) on the A11; then close and push. Later, if the user finds them: other game music and Guardian sounds.

**Session closed (2026-12-27)**
- User: gong approved (moment and length). Task 21 completed; Tasks 1 to 24 are all done. Everything committed and pushed.
- On the A11: `build/nimortal-task21d.apk` (music, sounds, sliders, new doors, gong).

**Open items**
1. Next task, to be chosen by the user: store build for Google Play (Claude's recommendation: release package, signing, AAB, both ABIs, playbook), first-launch introduction (legend, from `CameraAnimated`), or ads (planned in `appStatus.md`, no code yet).
2. Possible new files from the user: game music, `playerWin`, `playerLose` (steps in `TASKS.md` Task 21).
3. The author of "Cave Theme" may answer the user's email; not blocking, the track is CC0.
4. Not measured: cold start since Task 16.
5. Working rule: run the time-based tests (`final_scene`) apart from an APK export; on a busy PC they can fail.
6. Untracked on this PC only: `drafts/`, reference images and `help_texts*.txt` in the root, `Blender/NimortalCarved_copy.blend`, `finalScene_cave_draft.blend`, `finalScene_cave_v2.blend`, `app/images/vase.png.import`.

**Resume point**
No task in progress. Read this section, then ask the user to choose the next task (open item 1) and write it in `TASKS.md`.

### 2026-12-29

- User: try `audio_sources/backgroundMusic2.ogg` as the game music (listed as "set aside" in `TASKS.md` Task 21). Copied unchanged to `app/audio/backgroundMusic.ogg`; no code change. The old track stays in `audio_sources/backgroundMusic.ogg` and in Git.
- Measured: 212 s (old 280 s); -10.4 LUFS, about 3 dB louder than the old one (-13.3); about 0.8 s of near silence at each end, so about 1.6 s of pause at the loop. Not listened to by Claude.
- 26 tests pass. `build/nimortal-music2.apk` (63.2 MB) installed and started on the A11, no errors in the log. Not committed: trial.

**Resume point**
User listens on the A11 and keeps or rejects the track; if kept: title, author, link and licence for `audio_sources/README.md`, then commit.

**Update (2026-12-29, track kept)**
- Decisions (user): keep the new track, lower volume, loop pause fine; game and final-scene music at the same volume. Source given by the user, in `audio_sources/README.md` (the Pixabay page itself not opened by Claude).
- Done: -3.0 dB (game) and -1.7 dB (final scene), both -13.4 LUFS, the level of the old game music. 26 tests pass; the new volume checks fail with the old code. Docs EN/ES (04), `appStatus.md`, `TASKS.md` updated. `build/nimortal-music2b.apk` installed and started on the A11, no errors in the log.
- Untracked in `audio_sources/`: laughs and a growl from the user, not used yet.

**Resume point**
User checks the volumes on the A11; then push and choose the next task (store build recommended).

**Update (2026-12-29, silence after the gong)**
- User on the A11: final-scene music seems softer. Decisions (user): raise it 15 % (-1.7 to -0.5 dB); the game music cuts out when the gong sounds, silence until the final scene (the growl and the doors still sound).
- Done: `Audio.stop_music()`, called just before the gong. 26 tests pass; the new checks fail with the old code. `build/nimortal-music2c.apk` installed and started on the A11, no errors in the log; not yet heard by the user.
- Measured: with equal total loudness, the final track is 4 to 6 dB weaker above 500 Hz over its first 90 s; its loudness is mostly bass, which a small phone speaker probably plays badly. So 15 % (1.2 dB) may not be enough on the phone, while headphones may already sound balanced.

**Resume point**
User checks `music2c` on the A11 (speaker and headphones); then push and choose the next task (store build recommended).

**Update (2026-12-29, final-scene music equalised)**
- Decision (user): option A, medium version (bass -6 dB, treble +4 dB, limiter). Made from the original; command in `audio_sources/README.md`. In the game: -12.6 LUFS in total, -21.2 above 500 Hz (game music -13.4 and -20.4).
- 26 tests pass; `build/nimortal-music2d.apk` (63.4 MB) installed and started on the A11, no errors in the log. Not yet heard by the user.

**Resume point**
User checks `music2d` on the A11 (win a game; speaker and headphones); then push and choose the next task (store build recommended).

**Update (2026-12-29, music approved)**
- User: sounds right on the A11 (`build/nimortal-music2d.apk`). Commits `6034443`, `c392761` and `f5cec9f` pushed.

**Resume point**
No task in progress. User chooses the next task: store build for Google Play (recommended), first-launch introduction, or ads. Possible later: `playerWin` / `playerLose` sounds (candidates of the user, untracked, in `audio_sources/`).

**Update (2026-12-29, Task 25 opened)**
- User: store build. Analysis in `TASKS.md` Task 25; no project file changed. Main finding: Godot 4.5.1 targets Android API 35, Google Play asks for 36; Godot 4.7.2 (installed) targets 36.

**Resume point**
Task 25: user's decisions 1–5; then the Godot upgrade trial in a separate copy.

**Update (2026-12-29, decisions and Godot 4.7.2)**
- Decisions (user): 1A Godot 4.7.2, 2 package `com.msalvide.nimortal`, 3A no ads in the first test build, 4A icon candidates by Claude, 5A version 0.9.0 for the tests.
- Upgrade tried in a worktree and applied; results in `TASKS.md` Task 25. From now on open the project with Godot 4.7.2 only. A trial build with 4.7.2 is on the A11.

**Resume point**
Task 25: icon candidates for the user to pick; then Gradle template, release preset and upload key.
- Icon candidates A to D ready: `drafts/icon_candidates.png` (untracked; drafts, not final files). Trial worktree removed; its build kept as `build/nimortal-godot472.apk` (installed on the A11).

**Update (2026-12-29, icon, preset, test bundle)**
- User: Guardian icon; five commits pushed (`d119375`). Icon, version 0.9.0, release preset "Android" and Gradle template done; test bundle built and checked (details in `TASKS.md` Task 25).

**Resume point**
Task 25: user creates the upload key (keytool, own passwords, folder outside the project, backup) and enters it in Godot's export window; user checks the icon on the A11 and the testers rule in Play Console. Then signed release bundle.

**Update (2026-12-29, signed bundle)**
- User created the upload key and entered it in Godot. Signed bundle built and checked; the release version (as APK) is on the A11 next to the debug one. Godot's export window added default values to `export_presets.cfg` (no keystore data in it).

**Resume point**
Task 25: user plays a win and a loss with the release version on the A11, confirms the key backup and the testers rule in Play Console; then listing (EN/ES), graphics, privacy policy; internal test upload by the user.

**Update (2026-12-29, store material)**
- User: release version all good on the A11; key backed up; draft app created; 12 testers × 14 days needed.
- Drafts made: listing EN/ES, screenshots, feature graphic, privacy policy EN/ES (`store/`). Nothing published.

**Resume point**
Task 25: user reviews the drafts and decides the contact address, developer name and place of the privacy policy, and the target age; then declarations, internal test upload by the user, closed test with 12 testers.

**Update (2026-12-29, privacy pages online)**
- User approved graphics, 2A–5A; listing text changed by the user. Privacy pages uploaded by the user and checked online. Answers for the console forms in `store/play_console_answers.md`.

**Resume point**
Task 25, user: internal test upload (`build/nimortal-0.9.0-1.aab`), store listing, declarations, then closed test with 12 testers. *Join the Points!* has no Git repository (only its web pages are on GitHub): offered to the user, undecided.

**Update (2026-12-29, end of the day)**
- Commits pushed up to `4aa8800`; for the later ones, check `git status -sb` (ahead of `origin/main` = not pushed yet). User: store listing filled in `en-US`, `es-419`, `es-ES`; pictures labelled as AI except the fountain (inscriptions, door symbol and helmet sign came from ChatGPT or Gemini); content rating done, all ages.
- Decisions: ads every 4 games, added during the 14 days (Task 26). Purchase to remove ads: undecided.

**Open items**
- Untested: a 64-bit phone; the version installed from Play.
- `nimGuardian.glb` goes into the bundle without being used (≈ 5 MB before compression): could be excluded.
- *Join the Points!* has no Git repository: private repository left for another time (user).

**Resume point (next session)**
1. User, Play Console: remaining forms (`store/play_console_answers.md`), category Board, contact details.
2. User: internal test with `build/nimortal-0.9.0-1.aab`; add own account as tester; uninstall `Nimortal` from the A11, install it from Play. Release notes in three languages: "First test version of Nimortal. Can you defeat the Guardian of the temple?" / "Primera versión de prueba de Nimortal. ¿Podrás vencer al Guardián del templo?"
3. Claude: check that version on the A11 by USB.
4. Closed test with 12 testers or more; then Task 26 (ads).

### 2026-12-30

- User: store settings (category, contact, external marketing on) and internal test of 0.9.0 (1) published. The bundle was already in the Play Console library, so it was added from there.
- First installs from Play on the A11 failed (10:42 and 10:49, `status_code=1010`, "Delivery received non-OK response 2"): Google's server refused before any download; no old version installed, 16 GB free. It installed at 11:21 with the same bundle. Cause not confirmed; probably the delay after the first publication.
- Checked by Claude on the A11: version, installer Google Play, cold start 2.3 s three times, no engine errors, Back and reopening. Checked by the user: a loss, a win in random mode, language and volumes kept after closing. App content: nothing pending (user).

**Open items**
- Untested: a 64-bit phone.
- `nimGuardian.glb` in the bundle without being used: could be excluded in the next build.
- Purchase to remove ads: undecided.

**Resume point**
Task 25, user: closed test (countries, at least 12 testers, release with bundle 1 from the library, send to review). Meanwhile Task 26 (ads) can start with Google's test ads, once the user confirms the proposal in `TASKS.md`.

**Update (2026-12-30, closed test sent, Task 26 started)**
- User: closed test (Alpha) with bundle 1 (0.9.0) sent to Google: 177 countries and the rest of the world, testers by the Google group of *Fourteen*; category Puzzle. Google Play Games on PC is enabled there and was never tested: Claude suggests turning it off later.
- Task 26: ads proposal confirmed. Code, tests and a debug build with Google's test ads done and checked on the A11 (details in `TASKS.md`).

**Resume point**
Task 26, user: AdMob app, interstitial ad unit and GDPR message for Nimortal; give Claude the app ID and the ad unit ID. Then the privacy policy, the console forms and the release bundle with version code 2. Task 25, user: when Google approves the closed test, give the link to *Fourteen*.

**Update (2026-12-30, closed test approved, AdMob IDs)**
- Google approved the closed test (sent 11:49, published the same day).
- AdMob app and ad unit created by the user; IDs in the project. Debug builds still use Google's test ads and, on the A11, behave as if in Europe. `build/nimortal-ads2.apk` installed: no crash, but no consent message yet, because none is configured in AdMob.
- Privacy policy for the version with ads drafted (`store/privacy/`), not published: it goes online just before that version.

**Resume point**
Task 26, user: publish the GDPR message (English, Spanish, "Do not consent"); Claude checks it on the A11 with `nimortal-ads2.apk`. Then user's review of the policy, console forms, release bundle with version code 2. Task 25, user: closed-test link to *Fourteen*, 12 testers for 14 days.

**Update (2026-12-30, consent message)**
- GDPR message published by the user and checked on the A11 (details in `TASKS.md`). Claude had first advised to leave out the rest of the world, against what *Join the Points!* has; corrected.
- Console answers for the version with ads prepared in `store/play_console_answers.md`.

**Resume point**
Task 26, user: review the privacy policy drafts (`store/privacy/`), decide the version name. Then Claude: pages in `build/site/`, release bundle with version code 2. Then user: upload the pages, the console forms and the bundle (closed and internal test).

**Update (2026-12-30, bundle 0.9.1)**
- Decisions (user): policy approved, version 0.9.1, `nimGuardian.glb` out of the bundle. Commits pushed up to `5c9b2e7`.
- Signed bundle `build/nimortal-0.9.1-2.aab` built and checked. Its real ads and its start time are not checked: that needs the version installed from Play.

**Resume point**
Task 26, user, in this order: policy pages online (Claude checks them), console forms (`store/play_console_answers.md`, "Version with ads"), bundle 2 on the closed and internal tests. Then Claude checks the Play version on the A11.

**Session closed (2026-12-30)**
- Policy pages with ads online and checked. Data safety form saved by the user (preview correct), not sent for review yet.

**Open items**
- Closed-test link to *Fourteen*: not known whether it was given; the 14 days need 12 testers opted in.
- Not checked: release start time with ads, real ads, a 64-bit phone.
- Google Play Games on PC is enabled and was never tested: turn it off in Advanced settings (Claude's suggestion, undecided).
- Purchase to remove ads: undecided.

**Resume point (next session)**
1. User, App content: Ads = Yes; Advertising ID = Yes, with Analysis, Advertising or marketing, Fraud prevention. Skip if already done.
2. User, Closed testing → Alpha → new release: upload `build/nimortal-0.9.1-2.aab`, release notes from `store/play_console_answers.md`.
3. User, Internal testing → new release: same bundle from the library, same notes.
4. User, only then: Publishing overview → send everything for review.
5. Claude: check the Play version on the A11 by USB (version, start time, ads; never tap a real ad).

### 2026-12-31

- User: the *Fourteen* testers are assembled and testing begins on 2027-01-02; Google Play Games on PC disabled.
- Decision (user): offer an ad-free version for a single payment of USD 1.00. Task 27 opened in `TASKS.md`; form, moment and place of the button to be decided. No code changed.

**Open items**
- Not known yet whether steps 1–4 of the resume point of 2026-12-30 (console forms, bundle 0.9.1 (2), review) are done.
- Not checked: release start time with ads, real ads, a 64-bit phone.

**Resume point**
User: the console steps of 2026-12-30 and decisions 1–3 of Task 27. Then Claude checks the Play version on the A11 and starts Task 27.

**Update (2026-12-31, Task 27 decisions)**
- Decisions (user): purchase inside the free app; in 0.9.2, after 0.9.1 with ads; button in the Settings tab only.
- User is in Play Console, unsure which steps of 2026-12-30 are done; Claude gave a list to check.

**Resume point**
User reports what Play Console shows and completes the pending steps for 0.9.1 (2). Then Claude checks the Play version on the A11 and plans Task 27.

**Update (2026-12-31, 0.9.1 in review)**
- User: Alpha release 2 (0.9.1), Ads and Data safety sent for review; Advertising ID declared. The release was first refused because of an active build without `AD_ID`; pausing the internal track cleared it.

**Open items**
- Until the approval the testers get 0.9.0. Not confirmed: the opt-in link given to *Fourteen*, and 12 testers opted in.
- Not checked: real ads and start time of the release with ads, a 64-bit phone.
- The Alpha page still listed Google Play Games on PC after the user disabled it: check in Advanced settings.

**Resume point**
When Google approves: user puts bundle 2 on the internal test, resumes that track and updates the A11 from Play; Claude checks it by USB. Meanwhile: plan Task 27 with the user.

**Correction (2026-12-31, form factors)**
- Advanced settings, pasted by the user: Google Play Games on PC is still active, although it was reported as disabled; Android XR is active too. Neither was ever tested. To be turned off by the user (PC decided; XR to be decided).

**Update (2026-12-31, 0.9.1 approved)**
- Release 2 (0.9.1) and the App content forms published on the closed test (15:45, same day). Google Play Games on PC disabled and removed by the user; Android XR still active (undecided).

**Resume point**
User: bundle 2 on the internal test, resume that track, update the A11 from Play. Claude: check it by USB. Task 27: waiting for the user's approval of the plan and of the product ID `remove_ads`.

**Update (2026-12-31, Play version on the A11)**
- 0.9.1 (2) installed from Play. Start 2.5 s (0.9.0: 2.3 s), no engine errors, game screen correct, ads SDK started. No consent message on this phone in the release version (GDPR does not apply there).

**Resume point**
User plays four games on the A11 to see a real ad (close it, never tap it). Task 27: waiting for the user's approval of the plan and of the product ID `remove_ads`. Android XR: undecided.

**Update (2026-12-31, Task 26 completed)**
- User on the A11, version from Play: real ad on the fourth reset, music stops and comes back. Log: one ad, no errors. Task 26 closed.
- Decision (user): studio logo at start for the next app, noted in `GODOT_ANDROID_PLAYBOOK.md` §14; the user has an advanced draft.
- Docs 04 EN/ES: only the ads row updated; a full description of ads (and the purchase) in the docs is due with 0.9.2.

**Open items**
- Spelling of the studio name: the user wrote both ElementalsApps and ElementalApps.
- Android XR still active (undecided); opt-in link and 12 testers of *Fourteen* not confirmed; 64-bit phone not tested.

**Resume point**
Task 27: waiting for the user's approval of the plan and of the product ID `remove_ads`. Closed test starts 2027-01-02.

**Update (2026-12-31, Task 27 started)**
- Plan and product ID `remove_ads` approved (user). Step 1 (purchase code, no buttons yet) done; details in `TASKS.md`. Commits pushed up to `8b37bdb`.
- *Fourteen* (user): 10 of 15 testers have the app installed; at least 12 opted in are needed.
- Android XR: to be turned off (user's decision, 2026-12-31).

**Resume point**
Task 27 step 2: buttons in the Settings tab. User: turn off Android XR.

**Update (2026-12-31, Android XR)**
- Decision (user): Android XR stays as it is (option A). Play Console has no button to disable it, Google documents no way to do it, and only 2 XR devices are listed. The dedicated channel must not be selected.

**Update (2026-12-31, Task 27 step 2)**
- Purchase buttons in the Settings tab done (details in `TASKS.md`); debug build `build/nimortal-task27b.apk` for the A11 (icon "Nimortal (debug)", simulated purchase, nothing is charged).

**Resume point**
Task 27 step 3: user checks look and texts (EN/ES) on the A11 with `nimortal-task27b.apk`. Then step 4: privacy policy, console answers, docs.

**Update (2026-12-31, Task 27 steps 3 and 4)**
- Step 3 approved by the user on the A11. Step 4: policy drafts, console answers and docs EN/ES ready; nothing published.

**Resume point**
User reviews the policy drafts (new section 3 "Purchase"). Then Claude fills the pages into `build/site/`, checks the export that does not close, and builds the bundle 0.9.2 (3).

**Update (2026-12-31, bundle 0.9.2)**
- Policy approved (user); pages in `build/site/`, not online yet. Signed bundle `build/nimortal-0.9.2-3.aab` built and checked. The purchase against the real store is not tested.

**Resume point**
User, in this order: policy pages online (Claude checks them), then the console steps of 0.9.2 (`store/play_console_answers.md`, last section): bundle 3, product `remove_ads`, promo codes, license tester, forms, review.

**Update (2026-12-31, test purchase on the A11, 0.9.2 (3) from the internal test)**
- User: policy online; bundle 3 on the internal test; product `remove_ads` with option `buy` active, US price USD 1.00 (Argentina: ARS 1,650 plus taxes); license testing saved with `RESPOND_NORMALLY`, account of the A11 in the list.
- Google's window: "Test card, always approves", no charge. The product name appears in English: Spanish texts of the product probably missing in the console.
- **Purchase registered** by the game (20:13:36, it dropped its loaded ad). Not checked yet: thank-you line, state after a restart, no ads.
- **Bug 1, price missing on the button:** the text was written before Google Play answered. Fixed with a test that failed before (`374193a`, 36 tests pass); not in bundle 3. The price had also not reached the game before the purchase; suspected cause: the product was new (not proven).
- **Bug 2, open, blocks the release: black screen after buying**, music still playing. The game kept running and still black after going to the background and back twice; at 20:19 the picture was there again. Cause not known. Suspect: Google's window is locked to portrait and turns our landscape window to 720x1560 and back (*Join the Points!* is portrait). Not reproduced on the debug build with a rotation forced by adb (there the window became 720x720, not the same case).
- Claude's rotation test probably left the phone's screen stuck (frozen at 20:21); rotation settings were restored; the user was asked to restart the phone. Do not repeat that test with `cmd window fixed-to-user-rotation`.
- Local copies, not in Git: `build/logs/a11_purchase_2026-12-31.log`, `build/logs/a11_black_2026-12-31.png`.
- **Do not send bundle 3 to the Alpha.** Claude's proposal, not yet answered by the user: both fixes in 0.9.2 (4).

**Resume point (next session)**
1. User: restart the A11; open Nimortal (not the debug one): thank-you line in Settings, no purchase buttons? Reset 5 or 6 times: no ad? Which buttons were pressed during the black screen (Back, Home, power)?
2. User: refund the test order in Play Console with "Remove access"; check that the ads and the buttons come back.
3. Together: open Google's purchase window again and cancel it, with Claude recording the log: does the black screen always happen? Then find the cause and fix it.
4. After the user's yes: bundle 0.9.2 (4), internal test, price and purchase checked on the A11; Spanish texts of the product; then promo code, App access, Data safety, content rating and Alpha, sent together.
5. The closed test starts 2027-01-02 with 0.9.1, already published: nothing here blocks it. Check that at least 12 testers opted in (10 of 15 had installed it).
6. Spelling of the studio name: ElementalsApps or ElementalApps.

### 2027-01-01

- AdMob warning received by the user: `app-ads.txt` not found or invalid. Checked by Claude: `https://msalvide.github.io/app-ads.txt` is online and its publisher ID matches Nimortal's. In AdMob (user), *Join the Points!* is linked to Google Play; Nimortal has no store, needs review and has limited ad serving. The message does not name the app; probable reading: it is Nimortal, which has no public listing during the closed test (its public page gives 404).
- Found (user): the website field of Nimortal in Play Console is empty. To be filled with `https://msalvide.github.io`. Steps added to `TASKS.md` Task 25.
- During the closed test the testers may see few or no ads: not necessarily a bug.

**Resume point**
User: website field. Task 27: the resume point of 2026-12-31 is still valid, nothing of it done yet.

**Update (2027-01-01, purchase after a phone restart)**
- User: website field saved; A11 restarted. Checked by Claude by USB (0.9.2 (3) from Play): the game starts with a correct picture; Settings shows "Sin anuncios. ¡Gracias por tu compra!" and no purchase buttons; the log shows no consent request, no start of the ads SDK and no ad loading. Not checked: several games in a row.
- Black screen, from the log of 2026-12-31: Google's window stayed open for 4 minutes (20:09:32 to 20:13:36). Android resized the game's drawing surface to 720x1560 without destroying it, while the game was paused, and back to 1560x720 on return. Afterwards Android did show the game's surface, so the game itself was drawing black. No engine error at that moment. Suspect (not proven): Godot handles that resize during the pause badly.

**Resume point**
User: refund the test order with "Remove access". Then ads and buttons back; then the purchase window opened and cancelled while Claude records the log.

**Update (2027-01-01, refund and cancelled purchase window)**
- User: test order refunded with access removed; the purchase buttons are back. Log: the ads SDK starts and loads an ad again.
- Purchase window opened and cancelled by the user (outside tap, open 30 s): picture back, music playing. **The suspect of this morning is refuted:** Android did the same 1560x720 → 720x1560 → 1560x720 resize during the pause as in the purchase with the black screen, and the picture came back.
- Remaining differences of the black case: the purchase was completed (the game then dropped its loaded ad, just before it resumed), and the window was open 4 minutes instead of 30 s. Log: `build/logs/a11_cancel_2027-01-01.log` (not in Git).

**Resume point**
Second test purchase (test card, by the user) done in about 30 s with the log recording: black again, or not?

**Update (2027-01-01, black screen reproduced)**
- Second test purchase by the user (test card, window open 8 s, 10:17:52 to 10:18:00): **black screen again**. So 2 of 2 completed purchases go black, 1 of 1 cancelled window does not. The long wait is ruled out as the cause.
- Checked by Claude while black: the game window is in front, the game keeps drawing about 60 frames per second, all black; leaving and coming back (new drawing surface, same size) does not heal it; taps on Close and Settings show nothing. No engine error, no crash.
- Code that runs only after a completed purchase: save the flag, destroy the loaded ad (`ads.gd`), acknowledge the purchase, change the Settings texts. Destroying the ad as the game resumes is the first thing to test; not proven. In the debug build the same steps without Google's window gave no black screen.
- No matching Godot report found on the web.
- Local copies, not in Git: `build/logs/a11_purchase2_2027-01-01.log`, `build/logs/a11_black_2027-01-01.png`.

**Resume point**
User's decision: how to test the fix (test build installed by USB, or a new bundle on the internal test). The second test order needs a refund with access removed before the next purchase.

**Update (2027-01-01, fix for the black screen, price fix)**
- Tests by USB (user's decision, option A): a release build signed with the upload key replaced the Play version on the A11. Google Play then uses the **first** Google account of the phone, not the one that installed the game: that account had to be a license tester and an internal tester too (done by the user).
- **Black screen:** `ads.gd` no longer destroys the loaded ad on a purchase, it only drops it. One test purchase with that build (window open 29 s): picture correct, purchase registered, thank-you line. Before: 2 of 2 purchases black. Not proven yet: only one purchase, and the build had temporary diagnostics that read the picture every second for 15 s, which might hide the fault.
- **Price:** the query at the start got no answer (cause not known). Opening Settings now asks again (`Store.request_price()`): price seen on the A11.
- 37 tests pass (1 new). The temporary diagnostics are in `build/diag/` (not in Git, not in the app).

**Open items**
- Does the purchase check at the start also get lost sometimes? Then a refund, or a purchase after reinstalling, would go unnoticed until "Restore purchase".
- The A11 has the USB test build, not the Play version: uninstall it before installing from Play.
- The last test order needs a refund with access removed before the next purchase.

**Resume point**
Check the purchase query at the start; then bundle 0.9.2 (4) without diagnostics on the internal test, and a purchase there as the final check.

**Update (2027-01-01, start check, version code 4)**
- Five cold starts on the A11 with store events in the log: Google Play was already connected before the game asked (5 of 5), so the `connected` signal never came, and the price query waited for it. The purchase check at the start worked (5 of 5 found the purchase): refunds and reinstalls are noticed.
- Fix: the price is asked with the purchase check (`store.gd`). New test, fails with the old code; 38 tests pass. Not seen on the A11 yet.
- Version code 4 in the presets (name 0.9.2); bundle `build/nimortal-0.9.2-4.aab` next.

**Update (2027-01-01, bundle 0.9.2 (4))**
- `build/nimortal-0.9.2-4.aab` (77.1 MB) exported and checked: signature verified, same upload key as bundle 3, 0.9.2 (4), min 24, target 36, both ABIs, `BILLING` and `AD_ID`, no tests, no diagnostics. Not uploaded.

**Resume point**
User: refund the last order; uninstall Nimortal (not the debug one) from the A11; bundle 4 on the **internal** test only; install from Play. Then, with Claude recording the log: price on the button, test purchase, picture or black.

**Update (2027-01-01, 0.9.2 (4) from Google Play on the A11)**
- Price on the button at once. Test purchase by the user (window open 15 s): **picture correct**, no ad destroyed, no errors. After a restart: no ad requested, purchase kept. So with the fix 2 of 2 purchases are good (one without diagnostics); before it 2 of 2 were black. Why destroying the ad at that moment blackens the picture is not known.
- Commits pushed up to `e14fd01`; the later ones are local.

**Open items**
- Before the Alpha: Spanish texts of the product, promo code, App access, Data safety, content rating (`store/play_console_answers.md`).
- Order of the two releases: the closed test starts 2027-01-02 with 0.9.1. At least 12 testers opted in: not confirmed.
- Spelling of the studio name; a 64-bit phone is not tested.

**Resume point**
User: the console steps above, then bundle 4 from the library to the Alpha, all sent for review together.

**Decision (user, 2027-01-01)**
- Option A: the closed test starts on 2027-01-02 with 0.9.1; 0.9.2 (4) goes to the Alpha a few days later. The console forms can be prepared before, but are sent together with that release.
- Next subject (user): how to manage all the apps, the present two and future ones.

**Update (2027-01-01, managing the apps)**
- Order agreed by the user: 1) Git for *Join the Points!*; 2) its metrics, then its Tasks 44 and 45; 3) `APPS.md`, shared playbook and general `CLAUDE.md` in `apps_projects`; 4) ideas for the next app.
- `apps_projects` now holds only `JointThePoints` (moved and reduced by the user) and `Nim`. Step 1: local Git repository made there (`9b043ef`), 14 tests pass, clone identical. GitHub upload pending: the user creates the empty private repository.
- Studio name decided (user): **ElementalApps**, already the developer name on Google Play. A YouTube channel with that name will serve all the apps.

**End of the session (2027-01-01)**
- Play Console, Nimortal: closed test published, "12 testers participated for 1 day" (requirement: at least 12 testers during at least 14 days). Exactly 12, so no margin: one tester leaving would matter. If the count goes on without a break, the 14 days are complete around 2027-01-14/15.
- *Join the Points!*: Git and GitHub, new store listing live, two Shorts public on the YouTube channel ElementalApps. Details in its own files.

**Resume point (2027-01-02)**
1. User: news of the first day of testing at Fourteen; number of testers and days in the Control Panel.
2. Forms for 0.9.2, then the Alpha release a few days after the start (see "Open items" above).
3. Claude: check the two purchase bugs (ad destroyed on purchase, price when already connected) in *Join the Points!*; then `APPS.md` and the shared playbook.
4. User: draft idea of the next app; backup of the upload keys.
5. Dates: about 2027-01-08 views of the Shorts; about 2027-01-29 store visitors (before: 3 in 28 days).
