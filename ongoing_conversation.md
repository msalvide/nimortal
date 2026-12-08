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
