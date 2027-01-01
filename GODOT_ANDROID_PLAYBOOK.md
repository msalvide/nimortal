# Godot → Google Play playbook

Lessons from **Join the Points!** (Godot 4.7.2, Android, free + one-time purchase + AdMob), from first build (2026-11-11) to production (2026-12-01). Written 2026-12-03 to reuse in other projects. Copy this file into the new project and point to it from that project's `CLAUDE.md`.

Details and exact history: Join the Points! `TASKS.md` (Tasks 30–43), `ongoing_conversation_*.md`, `store/play_console_answers.md`, `JoinThePoints_production_performance.md`.

---

## 0. Order of work and timeline

What actually took time was waiting for Google, not code. Start the waiting items early.

| Step | Real duration (Join the Points!) | Start it when |
|---|---|---|
| Play Console developer account (personal) | done before | before anything |
| Release build (Gradle template, upload key, AAB) | 1 day | the game is playable |
| Internal test track | minutes; no review | first AAB |
| Privacy policy + listing + App content declarations | 1 day | first AAB |
| Closed test, first review | ≈ 1 day (Google estimated 7) | listing + declarations done |
| AdMob account review | 7 days (2026-11-13 → 11-20) | create the AdMob account on day 1 |
| **12 testers × 14 consecutive days** | 2026-11-17 → 11-30 | closed test approved; recruit before approval |
| Production access request | 1 day (estimated ≤ 7) | day 14 reached |
| Production review | ≈ 1 day | access granted |
| AdMob app review (after store link) | ≈ 1 day (estimated 2–3) | app live on Play |

Total from first AAB to production: ≈ 3 weeks.

## 1. Testing requirement (personal accounts created after 2023-11-13)

- Closed test with **≥ 12 testers opted in continuously for 14 days**, then "Apply for production" on the app Dashboard (questionnaire, answers ≤ 300 characters each).
- **Probably per app, not per account.** Google's help page words it per app ("test their apps before those apps are eligible") and does not mention a first-app exception. Check on day 1: create the new app as a draft and look at its Dashboard.
- Testers through a **Google Group** (joining the group = joining the test). Several groups can be added to the same track.
- Tester-swap communities work (Join the Points! used one: test the other members' apps, keep ours installed). Recruit 15–20: we had exactly 12, no margin.
- Dashboard shows "N testers participated for X days without interruption"; "Device acquisitions" on the developer home is installs, not the count.
- During the 14 days: **never uninstall the Play version** on your own phone; tell testers to update through Play, not uninstall/reinstall.
- Testers give real feedback: lag on a low-end phone, a crash on Exit, repeated boards, "hard to see dots under the finger". Ask them short numbered questions (when is it slow? a/b/c…).
- Keep the closed track after production: it becomes the pre-check track for each new version.

## 2. Android build (Godot 4.7.x)

- **Gradle build template** (Project → Install Android Build Template) is needed by both the AdMob and the Billing plugins and for an AAB. Export preset: `gradle_build/use_gradle_build=true`, format AAB, armeabi-v7a + arm64-v8a, min SDK 24, target SDK 36.
- **Upload key**: generated with `keytool` (JDK 17), stored outside the project and backed up; passwords only in Godot's export credentials (`.godot/export_credentials.cfg`), never in `export_presets.cfg`. Play App Signing on.
- **Package name** is permanent after the first upload: decide it first.
- **Version code** must rise at every upload (also when replacing a bundle in a draft release). Keep code and name the same in every preset.
- **Debug preset with its own package** (e.g. `<package>.debug`, name "(debug)", APK format) so test builds install next to the Play version. Different signature otherwise forces an uninstall.
- Commands: `godot --headless --path app --export-release "Android" ../build/x.aab`; debug APK: `--export-debug "Android APK (debug)" ../build/x_debug.apk`, then `adb install -r --no-incremental …`. The headless export leaves the Gradle daemon running: the shell command stays open after `[ DONE ] export`.
- `adb` may not be on PATH: `%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe`.
- Check every release AAB before upload: version code/name in the manifest, permissions (`AD_ID`, `BILLING`), signed with the upload key (SHA-256), size; arm64 native libraries 16 KB aligned (template default is fine).
- Warnings "no deobfuscation file / no native debug symbols": harmless for Godot.
- An Android export from the command line may finish the file and never close: Godot's console waits for the Gradle daemon it started. Run it with `GRADLE_OPTS=-Dorg.gradle.daemon=false` (Nimortal, 2026-12-31).

### Manifest traps

- Form factors (Advanced settings, 2026-12-31): Google Play Games on PC has Disable and then Remove; Android XR has no such button (leave the mobile channel selected).
- **Portrait lock** makes Play imply `android.hardware.screen.portrait` required, which blocked submission. Fix in `android/build/src/main/AndroidManifest.xml`:
  `<uses-feature android:name="android.hardware.screen.portrait" android:required="false" />`
- `android:appCategory="game"` (template default): exempts the game from Android 16's override of orientation/resizability on large screens.
- **`AD_ID` permission**: every active release on every track must have it once the Advertising ID declaration says "Yes". An old internal-test build without AdMob blocked new releases: pause that track or put a current build on it. Pausing cleared it both times (Join the Points!, Nimortal 2026-12-31): pause the internal track before creating the closed release, and resume it with the new build after the approval.

## 3. Performance and stability

- **Startup: Godot loads Android's whole system CA store (≈ 1.6 s on a Galaxy A11)** for its own TLS, even if the game never uses `HTTPRequest` (ads and billing are Java). Fix: `project.godot` `[network] tls/certificate_bundle_override="res://certs/ca_min.crt"` (one root certificate) and add `certs/*.crt` to the export include filter. Saved ≈ 0.4–0.6 s in release, ≈ 1.4 s in debug.
- Measuring a cold start: `adb shell am force-stop <pkg>`, `am start -W`, `adb logcat -v epoch`; markers `Start proc` → `godot: OpenGL API` → `OnGodotSetupCompleted` → `OnGodotMainLoopStarted`. `am start -W` TotalTime is only the first Android frame, not the game.
- **Crash on Exit**: `get_tree().quit()` on Android kills the process while the render thread still draws → `SIGABRT` "pthread_mutex_lock called on a destroyed mutex" (10/10 with the AdMob SDK running). Fix: on Android, save and send the app to the background (`Activity.moveTaskToBack(true)` through the `AndroidRuntime` singleton) instead of quitting.
- Use the `gl_compatibility` renderer for low-end phones.
- Crashes: Play Console → Android vitals → Crashes; limits ≈ 1.09 % crashes, 0.47 % ANRs.

## 4. AdMob (ads)

- Plugin used: Poing Studios `godot-admob-plugin` v5.1.0 (MIT) in `addons/admob`; Android only.
- **Create the AdMob account early**: account review took 7 days; live units get almost no fill until then (handle no-fill: no ad, game continues).
- Order at start: **UMP consent update → consent form if required → `MobileAds.initialize` → load ads only in the init callback** (loading earlier crashed the app).
- Debug builds always use Google's test units; release builds use the live units. For EEA consent tests, add the phone's hashed device ID to a debug-only list.
- Privacy & messaging: GDPR message (EN + ES, "Do not consent" button, GDPR countries) published; "Privacy options" menu entry shown only when UMP says it is required (the privacy policy promises it).
- **app-ads.txt** at the root of the developer website (Play listing "website" field), e.g. GitHub Pages: `google.com, pub-XXXXXXXXXXXXXXXX, DIRECT, f08c47fec0942fa0`.
- After the app is live on Play: AdMob → App settings → **link the store** (pick the Android entry, not "Windows PC"), check app-ads.txt "verified", then wait for the **AdMob app review** (email "App approved").
- Play Console **Advertising ID declaration**: "Yes" (advertising, analytics, fraud prevention). "Disable version errors" only while builds without AdMob exist; uncheck it afterwards.
- Ad placement that passed review: rewarded ad before a paid-for help (SOLUTION), interstitial every 4 new boards, never during play, no banner, no ads in the full version.

## 5. Google Play Billing (one-time purchase)

- Official `godot-google-play-billing` v3.3.0 (Billing Library 9.1.0) in `addons/GodotGooglePlayBilling`.
- Flow: connect → read purchases at start (owned/not owned replaces the local flag; no answer keeps it, so offline play works) → product details (price) → purchase → **acknowledge every unacknowledged purchase** (otherwise Google refunds after 3 days) → pending payments unlock when completed → `ITEM_ALREADY_OWNED` → read purchases again. Restore button reads purchases.
- Payments profile first; product = in-app product (non-consumable). Bulk price dialog only takes the profile's currency: enter the equivalent, then set the US row. The list may first take the amount as USD; on a second edit the selector is back in USD (Nimortal, 2026-12-31): check a few countries before activating.
- **License testers** (developer home → Settings → License testing): test card, refunds with "Remove access" to test the way back.
- Debug builds: a test unlock without the store.

## 6. Play Console: listing, declarations, reviewer access

- Privacy policy (EN + ES) hosted on GitHub Pages; covers AdMob data (advertising ID, approximate location, diagnostics), Billing, local saves only.
- Store listing texts kept in the repo (`store/store_listing.md`) and checked by a script against the limits (name 30, short 80, full 4,000). Graphics (512 icon, 1024 × 500 feature graphic, 1080 × 1920 screenshots) generated by Godot tool scripts from the real game (run with a window, not `--headless`).
- App content declarations (all 11): App access **Yes** when anything is paid (reviewers cannot pay); Ads yes; IARC rating with in-app purchases; Target audience 13+ (outside Families); Data safety from AdMob's list (approximate location, app interactions, crash logs, diagnostics, device IDs; collected and shared) + Purchase history if billing.
- **Reviewer access to paid content**: Play **promo codes** for the product (single-use, max 1 year validity) written in App access with the steps. Check before every submission that the code is unused and not expired.
- Managed publishing off: approved changes go live by themselves.
- Release notes are cleared when a bundle is replaced in a draft release: re-enter them.
- **Pages missing from the (translated) menu**: edit the URL ending instead: `/app/<app-id>/promotions`, `/app/<app-id>/advanced-distribution` (form factors). The browser's translation renames pages ("Shape factors", "Login details", app name translated in search results).
- **Form factors**: Play adds Google Play Games on PC and Android XR by default. Opt out if untested: PC has **Disable** on the form factors page; XR has none: exclude its device models in Monitor and improve → **Device catalog** (filter Form factor: Android XR); new XR models need rechecking.
- "For your next version" warnings (Android 15 edge-to-edge APIs, large-screen restrictions) come from the Godot engine library and the portrait lock: recommendations, not blockers.

## 7. After launch

- Weekly: Android vitals, Ratings and reviews (reply to all), Console inbox, AdMob reports, financial reports (bank account in the payments profile, or payouts are held).
- Visibility: first ratings from testers and friends; listing keywords (EN + ES) and first screenshots; store listing experiments once ≈ 100 visitors/week; in-app review prompt (Google In-App Review API, needs an Android plugin; no reward, no "do you like it?" gate).
- Judge after 2–4 weeks: visitors (found?), visitor → install conversion (convinced?), retention and revenue (liked?).

## 8. How we work (Claude sessions)

- `TASKS.md`: one task at a time; each task has origin, decisions (with date and "user"), steps as checkboxes, result; closed as "Completed [x] (date, version)".
- Daily log files (`ongoing_conversation_*.md`): one `### date` section per day, an "Open items" list and a resume point when pausing.
- Decisions are the user's; Claude proposes options with a recommendation and records the decision.
- Test scripts in `app/tests/` (headless), all run before every release; phone test of the debug build before every AAB.
- Every user-visible text in EN and ES (`locale/es.po`) with a translation test.
- Claude replies in English (the user practises it).

## 9. Version control (Git + GitHub)

Set up for Nimortal on 2026-12-08 (Task 2). Repeat for every new app on day 1, before any refactor.

**Layout**
- One **private** GitHub repository per app, under the personal account (e.g. `msalvide/nimortal`). An organization can be added later; repositories move into it with their history.
- Repository root = the app's project folder (game in `app/`, Blender sources in `Blender/`, `docs/`, notes), not only the Godot folder.

**Account (once)**
- Two-factor authentication on; Settings → Emails → "Keep my email addresses private".
- Commits use the noreply address, set per repository: `git config user.email "<id>+<user>@users.noreply.github.com"`.
- Sign-in on a PC: `git credential-manager github login` (browser + 2FA), run once by the user in an interactive terminal. A push from a background/non-interactive shell cannot open the sign-in window and fails with "Invalid username or token".

**New app checklist**
1. Root `.gitignore`: `*.blend1`, `*.apk`, `*.aab`, `*.keystore`, `*.jks`, OS clutter. Godot's `app/.gitignore` keeps `.godot/` and `/android/` out. **Never commit signing keys or passwords.**
2. Root `.gitattributes`: `* text=auto eol=lf`, plus Git LFS (`filter=lfs diff=lfs merge=lfs -text`) for `.blend`, `.glb`, images, `.exr`/`.hdr`, video, audio, fonts, `.pdf`/`.odt`, and any text file above 50 MB (GitHub warns above 50 MB and refuses above 100 MB per file). Keep a single `.gitattributes` at the root.
3. `git init -b main`, `git lfs install --local`, set the noreply email, `git add -A`.
4. Before the first commit, check: `git lfs ls-files` lists the big files; no non-LFS file above 50 MB; nothing from `.godot/` is staged.
5. User creates an empty private repository on GitHub (no README, .gitignore or license). Then `git remote add origin https://github.com/<user>/<repo>.git` and `git push -u origin main`.
6. Verify: clone into a temporary folder and compare every file (expect only CRLF → LF differences in text files).
7. Commit `.import` files and `*.uid` files: Godot needs them; do not commit `.godot/`.

**Everyday use**
- Commit at the end of each task step that works (small commits, message says what and why; mention the task number). Push at least at the end of each session: GitHub is the off-site backup.
- Before a risky change: commit first, so `git restore`/`git revert` can undo it.
- Close Godot or save all scenes before committing, so the commit has the saved state.
- LFS quota: every committed change to a big binary stores a new full copy. Avoid committing `.blend` files for every small edit; commit them at milestones. Check usage under Settings → Billing.
- Tag store releases: `git tag v1.0.0 && git push --tags` (version = `config/version` and Android version code).

## 10. Lessons from Nimortal (2026-12-08)

- **Galaxy A11 (SM-A115M) runs 32-bit Android** (`ro.product.cpu.abilist = armeabi-v7a`) although its CPU is 64-bit: an arm64-only APK fails with `INSTALL_FAILED_NO_MATCHING_ABIS`. Check with `adb shell getprop ro.product.cpu.abilist`; store builds need both ABIs.
- **Low-end GPUs are limited per pixel, not per triangle.** On the A11 (Adreno 506): every extra light and every real-time shadow adds cost for every pixel; large surfaces cost more than detailed small objects; `GPUParticles3D` fire was unusable. Bake lighting, one light at most, no real-time shadows, simple materials on big surfaces. Compatibility renderer ≈ 2× faster than Mobile there.
- **Editor start-up ≠ exported start-up**: the export converts text scenes to binary (Nimortal: 29 s in the PC editor, 9 s on the A11).
- Godot export filter "selected scenes" does not follow script `preload`s: list those resources explicitly.
- Frame rate without code: `adb shell am start -n <pkg>/com.godot.game.GodotApp --esa command_line_params --print-fps`, then `adb logcat -s godot`.
- One project, several test builds: custom feature tags in the export preset override project settings (`application/run/main_scene.<tag>`, `rendering/renderer/rendering_method.<tag>`).
- A locked phone pauses the app right after launch: turn on Developer options → Stay awake while testing over USB.

## 11. Lessons from Nimortal (2026-12-17)

- **Bake the lighting, draw unshaded.** Low-poly models with the lighting painted into one texture per object, unshaded materials and no lights took the Galaxy A11 from 2–3 fps to the 60 fps cap. The debug APK went from 481 MB to 78 MB. Check every new asset with a perf-probe build (a test scene that runs the real game scene and switches parts off).
- **Do not put scripts or signal connections inside a scene that is re-exported from Blender.** A new export replaces the scene and silently drops them. Connect from the parent scene's code instead, e.g. `$guardian.get_node("nimGuardian/AnimationPlayer").animation_finished.connect(...)`.
- **Wait for a visual effect with a signal, not a guessed timer.** For example, the vessel emits `fire_out` when its fade ends, and the game `await`s it.
- **`AnimationPlayer.stop()` rewinds to frame 0.** Make frame 0 of every animation the neutral pose, and a reset needs no extra "back" animation.
- **Blender → glTF with shape-key animation:** export in `ACTIONS` mode with the NLA muted during the export. In "NLA tracks" mode, most shape-key tracks became a single constant key. After every export, compare the animations in Godot numerically (sample each track), not only by eye.
- **Decimating a mesh with shape keys:** store each key's offsets as point attributes before Decimate (Collapse) and rebuild the keys afterwards. Copy the keys' static values and the NLA strip timing too. Rebinding by nearest surface attached lip vertices to the wrong lip.
- **Godot headless scripts (`-s`) that save scenes with `ResourceSaver`** may drop the UIDs in the header and `ext_resource` lines. Compare with the previous file and restore them before committing.
- **Headless export logs contain ANSI colour codes** and an early "DONE" line from the file scan. To wait for the end, match `DONE.*export`.
- **Cold start on the phone:** `adb logcat -c`, launch with `am start`, then take the time from the "Start proc" line to the first line the game prints. Discard the first run after installing.
- **Git:** stage and commit with explicit paths and check `git diff --cached --stat` first. A stray staged deletion once slipped into an unrelated commit; it was fixed forward, without rewriting history.
- **Project tests without an add-on:** a `SceneTree` script (`-s res://tests/run_tests.gd`) that runs `test_*` functions against the real scenes, with `await` for timers and animations, exits with code 1 on failure. `root.size` and `root.push_input()` work headless, so layout and real taps can be tested. Break the code on purpose once (mutation check) to prove each test can fail. (Nimortal, 2026-12-17)

## 12. Lessons from Nimortal (2026-12-29)

- **The Godot version sets the target SDK.** The Android template of 4.5.1 targets API 35, the one of 4.7.2 targets 36, which Google Play asks for since 2026-08-31. Check `config.gradle` inside the version's `android_source.zip` before planning a store build.
- **Try an engine upgrade in a separate worktree** (`git worktree add --detach <folder>`): tests, screenshots of the same views in both versions, cold start and fps on the phone; then apply it. 4.5.1 to 4.7.2 changed one line of `project.godot`, no code.
- **Godot 4.7 test builds:** start them with `<pkg>/com.godot.game.GodotAppLauncher` (`GodotApp` is refused with "not exported"); options passed with `--esa command_line_params` are ignored: use `command_line/extra_args` in the preset; `--scene` is refused in exported builds.
- **Release build is much faster to start than debug** (A11: 2.7 s against 5.5 s): measure start time on the release version. Export the release preset as APK (`export_format=0`, restore it afterwards) to test it by USB before the first upload.
- **Godot's export window stores the key path and password** in `app/.godot/export_credentials.cfg` (not in Git), and adds many default lines to `export_presets.cfg`: check that diff once, then commit it.
- **AI label in the store listing (new form):** Google asks which pictures were created or edited with AI, one by one. Write down the origin of every drawing and texture when it enters the project.
- **"Some languages have errors"** after adding translations only means that their texts are still empty.
- **Store pictures by script** (`store/tools/`): a window with borders cannot be larger than the PC screen; `root.borderless = true` gives real 1920 × 1080 pictures.

## 13. Lessons from Nimortal (2026-12-30)

- **First install from an internal test can fail** for a while after publishing (Play error 1010, "Delivery received non-OK response 2" in logcat). The same bundle installed about half an hour later: wait before rebuilding.
- **"Version code already used"** when uploading: the bundle is already in Play Console; add it to the release from the library.
- **AdMob plugin in a new project:** copy only `gdscript/src`, `internal`, `assets`, `android/bin/ads` and both `package.gd` files (a headless start downloads the binaries if one is missing). Every Android preset needs Gradle. Exclude `assets`, `ios`, `internal/mock`, `internal/editor` and `internal/exporters` from the export.
- **Count games on the reset button, not on the scene change:** Exit also rebuilds the game, behind the closed app, and an ad must not appear there.
- **"Do not consent" missing in the consent test:** a phone outside Europe, even with the EEA debug setting, follows the option "rest of the world". Select it too.

## 14. For the next app: studio logo at start (noted 2026-12-31)

- Decision (user, 2026-12-31): the next app shows the studio logo (the developer name on Google Play) in place of the Godot logo at start. The user has an advanced draft of the logo. Nimortal keeps the Godot logo.
- How: Project Settings → Application → Boot Splash: own PNG and background colour (`application/boot_splash/image`, `application/boot_splash/bg_color`). No code; the picture is static and shows while the engine loads.
- Logo simple and centred on a plain colour, so that it fits every screen shape. Android 12 and later first shows its own short screen with the app icon.
- An animated intro (own scene) adds its length to every start; a loading screen with a progress bar only pays off when the game takes long to load.
- The Godot logo is not required, but its MIT licence text must be included somewhere (for example a credits screen).
- Not tried yet in any project: check it on the phone, cold start included.

## Lessons of Nimortal, Task 27 (2027-01-01): purchases

- **Do not destroy a loaded ad when a purchase completes.** On the A11 (landscape, Compatibility, Godot 4.7.2, Poing AdMob 5.1.0) the picture stayed black after Google's window closed, with the music playing. Dropping the reference, without `destroy()`, solved it. Internal reason unknown.
- **Google Play may already be connected when the game asks** (`is_ready()` true at the start): the `connected` signal then never comes. Ask for products and purchases after checking `is_ready()`, not only from the signal.
- **Testing purchases by USB:** a release build signed with the upload key works, but Google Play uses the first Google account of the phone. That account must be a license tester and a tester of the track; otherwise "item not found".
- **Repeating a test purchase:** refund the order in Play Console with "Remove access".
